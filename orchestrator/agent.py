import os
import httpx
from shared.logging_utils import setup_logger

logger = setup_logger(__name__)

class OrchestratorAgent:
    def __init__(self):
        # We default to localhost for native testing, but this should be 
        # http://healthcare_agent:8001 when running inside Docker orchestration.
        self.healthcare_agent_url = os.getenv("HEALTHCARE_AGENT_URL", "http://localhost:8001")

    async def route_to_healthcare_agent(self, data: dict):
        """
        Takes incoming clinical payloads and leverages an A2A ping against the Healthcare Agent 
        to execute the ED triage rules.
        """
        logger.info("Routing intake data to Healthcare Agent...")
        try:
            # Assumes the A2A endpoint implemented inside healthcare_agent/app.py 
            a2a_endpoint = f"{self.healthcare_agent_url}/a2a/triage"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    a2a_endpoint, 
                    json=data, 
                    # Set comfortable timeout for LLM pinging inside the remote agent
                    timeout=45.0
                )
                
                if response.status_code == 200:
                    return {
                        "status": "success",
                        "orchestrator_status": "A2A Delivery Verified",
                        "triage_result": response.json()
                    }
                else:
                    logger.error(f"Healthcare A2A failed: {response.status_code} - {response.text}")
                    return {
                        "status": "error",
                        "message": f"A2A Endpoint returned HTTP {response.status_code}",
                        "details": response.text
                    }
                    
        except httpx.RequestError as e:
            logger.error(f"A2A connection rejected/timeout: {str(e)}")
            return {
                "status": "error", 
                "message": "Orchestrator failed to locate or connect to Healthcare Agent A2A layer."
            }
