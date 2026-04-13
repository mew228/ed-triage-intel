import sys
import os
# Append the root project directory to system path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI, HTTPException
from orchestrator.agent import OrchestratorAgent
from shared.middleware import setup_middleware
from shared.logging_utils import setup_logger

logger = setup_logger(__name__)

app = FastAPI(title="Orchestrator Agent - ED Triage Intel")
setup_middleware(app)

orchestrator_instance = OrchestratorAgent()

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Orchestrator on Port 8003...")
    app.state.agent = orchestrator_instance

@app.get("/")
async def root():
    return {"message": "Orchestrator Coordinator Operational"}

@app.post("/intake")
async def process_intake(data: dict):
    """
    Main intake endpoint. Coordinates sending raw data to the healthcare_agent via A2A.
    """
    logger.info("Received external intake request. Forwarding safely...")
    result = await app.state.agent.route_to_healthcare_agent(data)
    
    if result.get("status") == "error":
        raise HTTPException(status_code=502, detail=result)
        
    return result
