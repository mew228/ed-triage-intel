general_agent: uvicorn general_agent.app:app --host 0.0.0.0 --port ${PORT:-8000}
healthcare_agent: uvicorn healthcare_agent.app:app --host 0.0.0.0 --port ${PORT:-8001}
orchestrator: uvicorn orchestrator.app:app --host 0.0.0.0 --port ${PORT:-8003}
