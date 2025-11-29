"""Utility functions for Firebase authentication token verification."""

from firebase_admin import auth
from fastapi import HTTPException, status

def verify_token(token):
    """Verify Firebase ID token and return decoded token data."""
    try:
        decoded_token = auth.verify_id_token(token)
        return decoded_token
    except auth.InvalidIdTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token verification failed: {str(exc)}"
        ) from exc
