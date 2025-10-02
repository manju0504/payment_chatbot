#!/bin/bash
# Cleanup script to delete only user-uploaded documents and start fresh

echo "🧹 Cleaning up user documents..."

# Remove uploaded documents
echo "Removing uploaded documents..."
rm -f data/docs/*

# Remove vector indices
echo "Removing vector indices..."
rm -f data/index/*

# Remove chat history
echo "Removing chat history..."
rm -f data/history/*

echo ""
echo "✅ Cleanup complete!"
echo ""
echo "The following have been cleared:"
echo "  - data/docs/     (uploaded documents)"
echo "  - data/index/    (vector indices)"
echo "  - data/history/  (chat history)"
echo ""
echo "You can now start fresh with:"
echo "  python -m uvicorn main:app --reload"
