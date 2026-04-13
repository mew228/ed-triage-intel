import sys
import os
# Append the root project directory to system path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
from healthcare_agent.agent import HealthcareAgent
from shared.middleware import setup_middleware
from shared.logging_utils import setup_logger

logger = setup_logger(__name__)

app = FastAPI(title="Healthcare Agent - ED Triage Intel")
setup_middleware(app)

# Initialize the agent instance
healthcare_agent_instance = HealthcareAgent()

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Healthcare Agent on Port 8001 (A2A Compatible)")
    app.state.agent = healthcare_agent_instance

@app.get("/")
async def root():
    return {"message": "Healthcare Agent Operational"}

# Typical mount for an A2A compatible endpoint, processing requests via ADK
@app.post("/a2a/triage")
async def perform_triage_a2a(data: dict):
    # Let the A2A-configured ADK agent handle the raw request
    return app.state.agent.evaluate_severity(data)
