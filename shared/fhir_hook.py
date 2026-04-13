import os
import httpx
from shared.logging_utils import setup_logger

logger = setup_logger(__name__)

def extract_fhir_from_payload(request_body: dict) -> dict:
    """
    Extracts patient_id and fhir_token from incoming A2A request headers or body.
    Looks for x-fhir-patient-id and x-fhir-token in headers.
    """
    headers = request_body.get("headers", {})
    
    patient_id = headers.get("x-fhir-patient-id") or request_body.get("patient_id")
    fhir_token = headers.get("x-fhir-token") or request_body.get("fhir_token")
    
    fhir_base_url = os.getenv("FHIR_BASE_URL", "http://localhost:8080/fhir")
    
    return {
        "patient_id": patient_id,
        "fhir_token": fhir_token,
        "fhir_base_url": fhir_base_url
    }

def fetch_patient_bundle(patient_id: str, fhir_token: str, fhir_base_url: str) -> dict:
    """
    Makes authenticated FHIR API calls using httpx.
    Fetches Patient demographics, Observations (labs + vitals), MedicationRequests, DiagnosticReports.
    Returns a structured bundle summary dict with all patient data.
    """
    bundle = {
        "patient": None,
        "observations": [],
        "medication_requests": [],
        "diagnostic_reports": [],
        "errors": []
    }
    
    if not patient_id:
        bundle["errors"].append("patient_id is required")
        return bundle
        
    headers = {}
    if fhir_token:
        headers["Authorization"] = f"Bearer {fhir_token}"
        
    try:
        with httpx.Client(base_url=fhir_base_url, headers=headers, timeout=10.0) as client:
            # 1. Fetch Patient
            p_res = client.get(f"/Patient/{patient_id}")
            if p_res.status_code == 200:
                bundle["patient"] = p_res.json()
            else:
                bundle["errors"].append(f"Patient fetch failed: HTTP {p_res.status_code}")
                
            # 2. Fetch Observations
            obs_res = client.get("/Observation", params={"patient": patient_id})
            if obs_res.status_code == 200:
                bundle["observations"] = obs_res.json().get("entry", [])
            else:
                bundle["errors"].append(f"Observation fetch failed: HTTP {obs_res.status_code}")
                
            # 3. Fetch MedicationRequests
            med_res = client.get("/MedicationRequest", params={"patient": patient_id})
            if med_res.status_code == 200:
                bundle["medication_requests"] = med_res.json().get("entry", [])
            else:
                bundle["errors"].append(f"MedicationRequest fetch failed: HTTP {med_res.status_code}")
                
            # 4. Fetch DiagnosticReports
            diag_res = client.get("/DiagnosticReport", params={"patient": patient_id})
            if diag_res.status_code == 200:
                bundle["diagnostic_reports"] = diag_res.json().get("entry", [])
            else:
                bundle["errors"].append(f"DiagnosticReport fetch failed: HTTP {diag_res.status_code}")
                
    except httpx.RequestError as e:
        logger.error(f"FHIR network request failed: {str(e)}")
        bundle["errors"].append(f"Network error: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error in fetch_patient_bundle: {str(e)}")
        bundle["errors"].append("Internal server error during FHIR fetch")
        
    return bundle

def parse_observations(bundle: dict) -> dict:
    """
    Extracts key clinical values from the parsed FHIR bundle observations:
    HR, BP, RR, SpO2, temp, troponin, lactate, potassium, glucose, pH.
    Returns clean dict of named values with units.
    """
    parsed = {}
    
    search_terms = {
        "HR": ["heart rate", "pulse"],
        "BP": ["blood pressure", "systolic", "diastolic"],
        "RR": ["respiratory rate", "respiration"],
        "SpO2": ["spo2", "oxygen saturation", "o2 sat"],
        "temp": ["temperature", "body temp"],
        "troponin": ["troponin"],
        "lactate": ["lactate", "lactic acid"],
        "potassium": ["potassium"],
        "glucose": ["glucose"],
        "pH": ["ph", "arterial ph"]
    }
    
    observations = bundle.get("observations", [])
    
    for entry in observations:
        resource = entry.get("resource", {})
        if not resource:
            continue
            
        code_concept = resource.get("code", {})
        text_display = code_concept.get("text", "").lower()
        for coding in code_concept.get("coding", []):
            text_display += " " + coding.get("display", "").lower()
                
        value_quantity = resource.get("valueQuantity", {})
        value = value_quantity.get("value")
        unit = value_quantity.get("unit", "")
        
        matched_key = None
        for key, terms in search_terms.items():
            if any(term in text_display for term in terms):
                matched_key = key
                break
                
        if matched_key:
            components = resource.get("component", [])
            
            # Complex Observation e.g., Blood Pressure (Systolic & Diastolic)
            if components and matched_key == "BP":
                systolic = None
                diastolic = None
                for comp in components:
                    comp_text = comp.get("code", {}).get("text", "").lower()
                    for coding in comp.get("code", {}).get("coding", []):
                        comp_text += " " + coding.get("display", "").lower()
                    
                    if "systolic" in comp_text:
                        systolic = comp.get("valueQuantity", {}).get("value")
                    elif "diastolic" in comp_text:
                        diastolic = comp.get("valueQuantity", {}).get("value")
                
                if systolic is not None and diastolic is not None:
                    parsed["BP"] = {
                        "value": f"{systolic}/{diastolic}", 
                        "systolic": float(systolic) if type(systolic) in (float, int, str) else systolic, 
                        "diastolic": float(diastolic) if type(diastolic) in (float, int, str) else diastolic, 
                        "unit": "mmHg"
                    }
                    
            # Standard Observation
            elif value is not None:
                try:
                    parsed_val = float(value) if str(value).replace('.', '', 1).isdigit() else value
                except ValueError:
                    parsed_val = value
                    
                parsed[matched_key] = {"value": parsed_val, "unit": unit}
                
    return parsed
