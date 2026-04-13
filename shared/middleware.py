import os
import datetime
from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from shared.logging_utils import setup_logger

logger = setup_logger(__name__)

class ApiKeyMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        keys_env = os.getenv("VALID_API_KEYS", "")
        self.valid_keys = [k.strip() for k in keys_env.split(",") if k.strip()]

    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        
        # Allows requests to /.well-known/agent-card.json without auth
        if path == "/.well-known/agent-card.json":
            return await call_next(request)
            
        # Checks X-API-Key header on all incoming requests
        api_key = request.headers.get("X-API-Key")
        
        # Returns 401 JSON response for missing or invalid keys
        if not api_key:
            return JSONResponse(
                status_code=401, 
                content={"error": "Missing X-API-Key header"}
            )
            
        if not self.valid_keys or api_key not in self.valid_keys:
            return JSONResponse(
                status_code=401, 
                content={"error": "Invalid API Key"}
            )
            
        # Logs all authenticated requests with timestamp and caller info
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        client_ip = request.client.host if request.client else "unknown"
        logger.info(f"[{timestamp}] Authenticated request Path: {path} Caller IP: {client_ip}")

        return await call_next(request)

async def inject_fhir_context(request: Request, call_next):
    """
    Extracts FHIR token from request and attaches it to request state for downstream use.
    """
    fhir_token = request.headers.get("X-FHIR-Token") or request.headers.get("x-fhir-token")
    request.state.fhir_token = fhir_token
    
    return await call_next(request)

def setup_middleware(app: FastAPI):
    # Added injected interceptors so they wrap effectively
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    app.add_middleware(ApiKeyMiddleware)
    
    # Mount the functional HTTP middleware
    app.middleware("http")(inject_fhir_context)
