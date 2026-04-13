import sys
import os
# Append the root project directory to system path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
from general_agent.agent import GeneralAgent
from shared.middleware import setup_middleware
from shared.logging_utils import setup_logger

logger = setup_logger(__name__)

app = FastAPI(title="General Agent - ED Triage Intel")
setup_middleware(app)

@app.on_event("startup")
async def startup_event():
    logger.info("Starting General Agent...")
    app.state.agent = GeneralAgent()

@app.get("/")
async def root():
    return {"message": "General Agent Operational"}

@app.post("/process")
async def process_intake(data: dict):
    # Process the data using the agent
    return {"status": "success", "message": "Intake processed by General Agent", "data": data}
