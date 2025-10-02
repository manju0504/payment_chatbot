from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from datetime import timedelta
from api.chat_endpoints import router as chat_router
from api.document_upload import router as upload_router
from api.auth_middleware import (
    authenticate_user,
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    get_current_user
)
from storage.store import accepted_exts
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

app = FastAPI(
    title='Payment Chatbot - Multi-Stakeholder Document Intelligence',
    version='1.0.0',
    description='AI-powered chatbot for payment document analysis with role-based access',
    docs_url='/docs',
    redoc_url='/redoc'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*']
)

# Serve frontend files
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

# Root redirect
@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/frontend/chat_interface.html")

# Include routers
app.include_router(chat_router)
app.include_router(upload_router)

# Authentication endpoints
class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict

@app.post('/api/auth/login', response_model=LoginResponse, tags=['Authentication'])
async def login(request: LoginRequest):
    """
    Login endpoint to obtain JWT access token.
    
    Demo credentials:
    - product_lead@company.com / password123
    - tech_lead@company.com / password123
    - compliance@company.com / password123
    - bank_alliance@company.com / password123
    - demo@company.com / demo123
    """
    user = authenticate_user(request.email, request.password)
    
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["email"], "role": user["role"]},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "user_id": user["user_id"],
            "email": user["email"],
            "role": user["role"],
            "full_name": user["full_name"]
        }
    }

@app.get('/api/auth/me', tags=['Authentication'])
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current authenticated user information"""
    return {
        "user_id": current_user["user_id"],
        "email": current_user["email"],
        "role": current_user["role"],
        "full_name": current_user["full_name"]
    }

# Health check
@app.get('/api/health', tags=['System'])
def health():
    """System health check endpoint"""
    return {
        'status': 'ok',
        'accepted_exts': accepted_exts(),
        'version': '1.0.0'
    }

# Startup event
@app.on_event("startup")
async def startup_event():
    logging.info("🚀 Payment Chatbot starting up...")
    logging.info("📚 Loading transformer models (this may take a minute)...")
    
    # Pre-load models to cache
    try:
        from vector_db.embedding_service import get_embedding_model
        from services.qa_inference import qa_model
        get_embedding_model()
        logging.info("✅ Models loaded successfully")
    except Exception as e:
        logging.warning(f"⚠️  Model pre-loading failed: {e}")
    
    logging.info("✨ Application ready!")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    logging.info("👋 Payment Chatbot shutting down...")
