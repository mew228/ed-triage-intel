# 🚨 ED Triage Intel
### Emergency Department AI Triage Agent — Agents Assemble Hackathon 2026

[![Hackathon](https://img.shields.io/badge/Hackathon-Agents%20Assemble%202026-red?style=for-the-badge)](https://agentsassemble.devpost.com)
[![Platform](https://img.shields.io/badge/Platform-Prompt%20Opinion-blue?style=for-the-badge)](https://app.promptopinion.ai)
[![Protocol](https://img.shields.io/badge/Standard-A2A%20%7C%20FHIR-green?style=for-the-badge)](#)
[![Status](https://img.shields.io/badge/Status-Live%20%26%20Published-brightgreen?style=for-the-badge)](#)

---

## 🏥 The Problem

Every year, **136 million patients** visit Emergency Departments in the US. Triage nurses make life-or-death urgency decisions under extreme time pressure, often with incomplete information spread across clinical notes, lab systems, and medication records.

**The result:** Undertriage misses critical conditions. Overtriage overwhelms resources. Both cost lives.

Current triage tools are static checklists. They don't reason. They don't synthesize. They don't learn from clinical protocols.

---

## 💡 The Solution

**ED Triage Intel** is an A2A-compliant healthcare AI agent built on the Prompt Opinion platform that performs real-time, protocol-grounded triage assessments for Emergency Department patients.

Given a patient, it:

- 📊 **Reads** clinical notes, lab results, vital signs, and medication lists via FHIR
- 🧠 **Reasons** using embedded ESI triage protocols, critical lab thresholds, sepsis criteria, and care routing guides
- 🚨 **Outputs** a structured triage report with urgency score, risk flags, specialist routing, and immediate next steps
- 🤝 **Communicates** with other agents via A2A protocol — consultable by any agent in the Prompt Opinion ecosystem

---

## 🎯 Example Output

Given a real patient presenting with chest pain, here is what ED Triage Intel produces:

```
🚨 URGENCY SCORE: 1/5 — Resuscitation
⏱ MAX WAIT TIME: 0 minutes

📋 CLINICAL SUMMARY:
67-year-old male presents with acute inferior STEMI complicated by cardiogenic 
shock, severe hypotension, hypoxemia, acute on chronic renal failure, severe 
hyperkalemia, and metabolic acidosis. Condition is life-threatening and requires 
immediate aggressive intervention including emergent cardiac catheterization.

⚠️ KEY RISK FLAGS:
- Inferior STEMI: ST elevation in leads II, III, aVF
- Cardiogenic Shock: BP 88/56 mmHg, JVD, S3 gallop, pulmonary edema, GCS 13
- Critical Troponin I: 2.84 → 4.12 ng/mL (rising — active infarction)
- Critical Metabolic Acidosis: pH 7.28, Lactate 3.1 mmol/L
- Severe Hyperkalemia: K+ 5.9 mEq/L (cardiac arrhythmia risk)
- Acute on Chronic Kidney Injury: Creatinine 2.1 mg/dL, eGFR 32
- Hypoxemia: SpO2 91% on 2L O2, pO2 62 mmHg

🏥 ROUTE TO: Cardiology (Cath Lab), Critical Care (ICU), Anesthesia, Nephrology, Endocrine
📞 ACTIVATION: STAT Cath Lab activation | Cardiology paged | Anesthesia on standby

⚡ IMMEDIATE NEXT STEPS:
1. Activate cardiac catheterization laboratory STAT (door-to-balloon <90 min)
2. Initiate dopamine infusion; establish arterial line and CVP monitoring
3. Increase O2 to 15L NRB mask; prepare for intubation
4. Calcium gluconate 1g IV for hyperkalemia; repeat K+ in 1 hour
5. Hold Metformin immediately; nephrology consult placed
6. Initiate insulin drip per hyperglycemia protocol

🔄 REASSESSMENT TRIGGER:
Any deterioration in vital signs, GCS, cardiac rhythm, or failure to achieve 
target door-to-balloon time requires immediate escalation.
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Prompt Opinion Platform               │
│                                                         │
│  ┌─────────────┐    A2A Protocol    ┌────────────────┐  │
│  │ General Chat │ ─────────────────► │ ED Triage Intel│  │
│  │    Agent    │                    │     Agent      │  │
│  └─────────────┘                    └───────┬────────┘  │
│                                             │           │
│                              ┌──────────────┼──────┐    │
│                              │              │      │    │
│                         ┌────▼────┐  ┌──────▼───┐  │    │
│                         │  FHIR   │  │ Vector   │  │    │
│                         │ Server  │  │  Store   │  │    │
│                         │(Patient │  │(Protocol │  │    │
│                         │  Data)  │  │  Docs)   │  │    │
│                         └─────────┘  └──────────┘  │    │
└─────────────────────────────────────────────────────────┘
```

**Data flow:**
1. Clinician asks general chat agent to consult ED Triage Intel for a patient
2. General agent sends A2A request with patient context + FHIR token
3. ED Triage Intel queries FHIR server for labs, vitals, meds, notes
4. Agent searches VectorStore (protocol docs) for relevant clinical guidelines
5. Agent synthesizes all data and returns structured triage report
6. General agent presents the report to the clinician

---

## 📚 Knowledge Base

The agent is grounded in **4 clinical protocol documents**, purpose-built for this project:

| Document | Contents |
|----------|----------|
| `01_ESI_Triage_Protocol.docx` | Emergency Severity Index 5-level system, decision rules, reassessment triggers |
| `02_Critical_Lab_Values.docx` | Panic thresholds for 12 key lab tests with clinical escalation actions |
| `03_Sepsis_Screening_Criteria.docx` | qSOFA scoring, SIRS criteria, septic shock definition, Hour-1 Bundle |
| `04_Care_Team_Routing_Guide.docx` | 10 specialties with trigger criteria, ESI priority, and activation methods |

All documents are embedded as vector stores within the Prompt Opinion platform, enabling semantic search during triage reasoning.

---

## ⚙️ Technical Configuration

| Setting | Value |
|---------|-------|
| Platform | Prompt Opinion (Darena Health) |
| Agent Type | BYO Agent (A2A enabled) |
| Context | Patient scope |
| Grounding | VectorStore (ED Triage Protocols collection) |
| FHIR Context | Enabled — SHARP Extension Specs |
| A2A Protocol | Enabled — consultable by any agent |
| Skill | `ED Triage Assessment` |

---

## 🧠 System Prompt Design

The agent uses a carefully engineered system prompt that enforces:

- **Strict output format** — consistent structured report every time
- **Protocol-grounded reasoning** — all decisions reference the 4 uploaded clinical documents
- **Conservative escalation rules** — when in doubt, always assign higher urgency
- **Clinical safety guardrails** — critical lab values always trigger minimum ESI-2
- **Sepsis detection** — automatic Hour-1 Bundle flag when qSOFA ≥ 2
- **Incomplete data handling** — conservative urgency assignment when data is missing

---

## 🩺 Clinical Protocols Implemented

- **ESI (Emergency Severity Index)** — 5-level triage with resource prediction
- **qSOFA** — Quick SOFA sepsis screening (altered mentation, RR ≥22, SBP ≤100)
- **SIRS Criteria** — Systemic Inflammatory Response Syndrome detection
- **ACS Protocol** — Troponin-based STEMI/NSTEMI escalation
- **Critical Lab Thresholds** — Troponin, Lactate, Potassium, pH, Glucose, and 8 others
- **Specialty Routing Matrix** — 10 specialties with evidence-based trigger criteria

---

## 🏆 Why This Matters

**For clinicians:** Instant, protocol-consistent second opinion on every ED patient — available at 3 AM when the department is overwhelmed and fatigue affects judgment.

**For hospitals:** Reduced undertriage rates, faster door-to-specialist times, and documented clinical reasoning for every triage decision.

**For the healthcare system:** An agent that can be composed with other specialist agents — a cardiology agent, a pharmacy agent, a discharge planning agent — into a full clinical decision support pipeline.

---

## 📋 Judging Criteria Alignment

| Criterion | How ED Triage Intel Addresses It |
|-----------|----------------------------------|
| **AI Factor** | Generative reasoning across unstructured clinical notes, labs, vitals — impossible with rule-based systems |
| **Potential Impact** | ED undertriage contributes to preventable deaths; faster ESI-1/2 identification directly saves lives |
| **Feasibility** | Built on open standards (A2A, FHIR, MCP) — deployable in any FHIR-enabled hospital system today |

---

## 🚀 How to Test

1. Visit the **Prompt Opinion Marketplace** and find **ED Triage Intel**
2. Load any patient with clinical data into your workspace
3. In the general chat agent, type:
   > *"Consult with ED Triage Intel and give me a full triage assessment for this patient"*
4. The agent will return a complete structured triage report grounded in clinical protocols

---

## 👤 Author

**Maharshi Nath** — mew228  
Built for the **Agents Assemble: The Healthcare AI Endgame** Hackathon  
Submission Period: March 4 – May 11, 2026  

---

## 📄 License

This project was built for the Agents Assemble Hackathon 2026 on the Prompt Opinion platform.  
Clinical protocols referenced are based on publicly available emergency medicine guidelines (ESI, qSOFA, SIRS, ACS).

---

*"The era of building AI in silos is over."* — Agents Assemble 2026