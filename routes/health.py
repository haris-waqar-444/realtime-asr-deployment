"""
Health check API routes.

This module provides health check endpoints for monitoring service status.
These endpoints are typically used by load balancers and monitoring systems
to verify that the service is running correctly.

Routes:
    GET/HEAD /health: Health check endpoint that returns service status
"""

from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter()


@router.api_route(
    "/health", methods=["GET", "HEAD"], summary="Health Check", tags=["Monitoring"]
)
async def health_check():
    """Health check endpoint for monitoring service status."""
    return JSONResponse(status_code=200, content={"status": "ok"}) 