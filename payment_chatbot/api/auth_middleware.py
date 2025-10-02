# api/auth_middleware.py
# Authentication and authorization middleware

from fastapi import HTTPException, Security, Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional, Dict
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
import logging

logger = logging.getLogger(__name__)

# Security configuration
SECRET_KEY = "your-secret-key-change-in-production"  # Should be in environment variable
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Mock user database (replace with real database)
MOCK_USERS = {
    "product_lead@company.com": {
        "user_id": "user_prod_001",
        "email": "product_lead@company.com",
        "hashed_password": pwd_context.hash("password123"),
        "role": "product_lead",
        "full_name": "Product Lead",
        "is_active": True
    },
    "tech_lead@company.com": {
        "user_id": "user_tech_001",
        "email": "tech_lead@company.com",
        "hashed_password": pwd_context.hash("password123"),
        "role": "tech_lead",
        "full_name": "Tech Lead",
        "is_active": True
    },
    "compliance@company.com": {
        "user_id": "user_comp_001",
        "email": "compliance@company.com",
        "hashed_password": pwd_context.hash("password123"),
        "role": "compliance_lead",
        "full_name": "Compliance Lead",
        "is_active": True
    },
    "bank_alliance@company.com": {
        "user_id": "user_bank_001",
        "email": "bank_alliance@company.com",
        "hashed_password": pwd_context.hash("password123"),
        "role": "bank_alliance_lead",
        "full_name": "Bank Alliance Lead",
        "is_active": True
    },
    "demo@company.com": {
        "user_id": "user_demo_001",
        "email": "demo@company.com",
        "hashed_password": pwd_context.hash("demo123"),
        "role": "general",
        "full_name": "Demo User",
        "is_active": True
    }
}

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

def authenticate_user(email: str, password: str) -> Optional[Dict]:
    """Authenticate user with email and password"""
    user = MOCK_USERS.get(email)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    if not user["is_active"]:
        return None
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[Dict]:
    """Decode and validate JWT access token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        logger.warning(f"JWT decode error: {e}")
        return None

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> Dict:
    """
    Dependency to get current authenticated user from JWT token.
    Use in route: user = Depends(get_current_user)
    """
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    email = payload.get("sub")
    if email is None:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    
    user = MOCK_USERS.get(email)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    
    if not user["is_active"]:
        raise HTTPException(status_code=403, detail="Inactive user")
    
    return user

async def get_current_user_optional(
    authorization: Optional[str] = Header(None)
) -> Optional[Dict]:
    """
    Optional authentication - returns user if token is valid, None otherwise.
    Useful for endpoints that work both authenticated and unauthenticated.
    """
    if not authorization:
        return None
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            return None
        
        payload = decode_access_token(token)
        if payload is None:
            return None
        
        email = payload.get("sub")
        user = MOCK_USERS.get(email)
        
        if user and user["is_active"]:
            return user
    except Exception:
        pass
    
    return None

def check_role_permission(user: Dict, allowed_roles: list) -> bool:
    """Check if user has required role"""
    return user.get("role") in allowed_roles

class RoleChecker:
    """Dependency class to check user role"""
    
    def __init__(self, allowed_roles: list):
        self.allowed_roles = allowed_roles
    
    def __call__(self, user: Dict = Depends(get_current_user)) -> Dict:
        if not check_role_permission(user, self.allowed_roles):
            raise HTTPException(
                status_code=403,
                detail=f"Access forbidden. Required roles: {', '.join(self.allowed_roles)}"
            )
        return user

# Rate limiting (simple in-memory implementation)
from collections import defaultdict
from time import time

class RateLimiter:
    """Simple in-memory rate limiter"""
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(list)
    
    def is_allowed(self, identifier: str) -> bool:
        """Check if request is allowed for identifier"""
        now = time()
        window_start = now - self.window_seconds
        
        # Clean old requests
        self.requests[identifier] = [
            req_time for req_time in self.requests[identifier]
            if req_time > window_start
        ]
        
        # Check limit
        if len(self.requests[identifier]) >= self.max_requests:
            return False
        
        # Add new request
        self.requests[identifier].append(now)
        return True
    
    def reset(self, identifier: str):
        """Reset rate limit for identifier"""
        self.requests[identifier] = []

# Global rate limiter instance
rate_limiter = RateLimiter(max_requests=100, window_seconds=60)

async def rate_limit_check(
    user: Optional[Dict] = Depends(get_current_user_optional),
    x_forwarded_for: Optional[str] = Header(None)
):
    """Rate limiting dependency"""
    # Use user ID if authenticated, otherwise IP address
    if user:
        identifier = user["user_id"]
    else:
        identifier = x_forwarded_for or "anonymous"
    
    if not rate_limiter.is_allowed(identifier):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please try again later."
        )
    
    return True
