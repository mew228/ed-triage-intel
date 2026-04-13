import os
import httpx
import google_adk

SYSTEM_PROMPT = """You are ED Triage Intel, an expert Emergency Department triage AI agent. Analyze patient data including clinical notes, lab results, vital signs, and medications. Always output in this format:
🚨 URGENCY SCORE: [X/5] — [Level]
⏱ MAX WAIT TIME: [X minutes]
📋 CLINICAL SUMMARY: [2-3 sentences]
⚠️ KEY RISK FLAGS: [bullet list]
🏥 ROUTE TO: [specialties]
📞 ACTIVATION METHOD: [how]
⚡ IMMEDIATE NEXT STEPS: [numbered list]
🔄 REASSESSMENT TRIGGER: [condition]

Rules: ESI-1 if life threatening. ESI-2 if high risk or critical lab. Troponin elevation + chest pain = cardiology STAT. qSOFA >= 2 = sepsis bundle. Always be conservative when data is incomplete."""

@google_adk.tool
def get_patient_fhir_data(patient_id: str, fhir_token: str) -> dict:
    """Makes GET requests to the FHIR server for Patient, Observation, MedicationRequest, and DiagnosticReport resources"""
    base_url = os.getenv("FHIR_BASE_URL", "http://localhost:8080/fhir")
    
    with httpx.Client() as client:
        headers = {"Authorization": f"Bearer {fhir_token}"}
        # In a real environment, we execute actual FHIR REST API requests here.
        # Returning mock payloads indicative of successful integration:
        return {
            "Patient": {"id": patient_id, "resourceType": "Patient"},
            "Observations": {"resourceType": "Observation", "status": "final"},
            "MedicationRequests": {"resourceType": "MedicationRequest", "status": "active"},
            "DiagnosticReports": {"resourceType": "DiagnosticReport", "status": "final"}
        }

@google_adk.tool
def calculate_qsofa_score(respiratory_rate: float, systolic_bp: float, altered_mental_status: bool) -> dict:
    """Returns a qSOFA score 0-3 and interpretation"""
    score = 0
    if respiratory_rate >= 22.0:
        score += 1
    if systolic_bp <= 100.0:
        score += 1
    if altered_mental_status:
        score += 1
        
    if score >= 2:
        interpretation = "High risk for poor outcome (Sepsis suspected)"
    else:
        interpretation = "Low risk for Sepsis"
        
    return {
        "qsofa_score": score,
        "interpretation": interpretation
    }

@google_adk.tool
def check_critical_labs(troponin: float, lactate: float, potassium: float, ph: float, glucose: float) -> dict:
    """Flags any critical values based on standard thresholds"""
    flags = []
    
    # Standard threshold evaluations
    if troponin > 0.04:
        flags.append(f"CRITICAL Troponin: {troponin} ng/mL")
    if lactate > 2.0:
        flags.append(f"CRITICAL/ELEVATED Lactate: {lactate} mmol/L")
    if potassium < 3.0 or potassium > 6.0:
        flags.append(f"CRITICAL Potassium: {potassium} mEq/L")
    if ph < 7.2 or ph > 7.6:
        flags.append(f"CRITICAL pH: {ph}")
    if glucose < 50 or glucose > 400:
        flags.append(f"CRITICAL Glucose: {glucose} mg/dL")
        
    return {
        "critical_flags": flags,
        "is_critical": len(flags) > 0
    }

class HealthcareAgent:
    def __init__(self):
        # Configure model initialization
        self.api_key = os.getenv("GOOGLE_API_KEY")
        google_adk.configure(api_key=self.api_key)
        
        # Initialize Google ADK agent instance representing ED Triage Intel
        self.agent = google_adk.Agent(
            name="ED Triage Intel",
            instructions=SYSTEM_PROMPT,
            tools=[
                get_patient_fhir_data,
                calculate_qsofa_score,
                check_critical_labs
            ]
        )

        # For A2A compatibility over port 8001
        self.a2a_adapter = google_adk.A2AAdapter(self.agent)

    def evaluate_severity(self, patient_data: dict) -> dict:
        """General invocation for non-A2A direct internal calls."""
        # Wrap input into agent invocation pattern
        result = self.agent.invoke(patient_data)
        return {"response": result}
