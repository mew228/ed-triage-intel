FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose ports for all three potential services
EXPOSE 8000
EXPOSE 8001
EXPOSE 8003

# Default launch path (overridable by docker-compose command or Procfile)
CMD ["uvicorn", "general_agent.app:app", "--host", "0.0.0.0", "--port", "8000"]
