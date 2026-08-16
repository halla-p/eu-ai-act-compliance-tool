# 🇪🇺 EU AI Act Compliance & Risk Triage Engine

An interactive legal diagnostic tool designed to triage artificial intelligence systems against the statutory requirements of **Regulation (EU) 2024/1689 (EU AI Act)**.

The application evaluates organizational roles, technical architectures, and intended use cases against statutory rules, mapping out mandatory obligations and generating an executive PDF compliance report.

---

## Legal & Architectural Scope

The rules engine applies a sequential statutory pipeline to evaluate compliance obligations:

* **Value Chain Role Determination (Arts. 3 & 25):** Classifies entities (Provider, Deployer, Importer, Distributor) and models legal role transformation/handover triggered by rebranding, substantial modifications, or intended purpose shifts on high-risk systems.
* **Material & Territorial Scope (Art. 2):** Assesses EU nexus criteria alongside statutory exclusions (military/defence, pure R&D, personal non-professional use, open-source carve-outs).
* **Prohibited AI Practices (Art. 5):** Flags banned practices (e.g., cognitive behavioural manipulation, untargeted facial scraping, biometric categorization of sensitive traits, social scoring) that override downstream processing.
* **Cascading High-Risk Classification (Art. 6 & Annexes I/III):**
  * **Annex I (Product Safety):** Evaluates Section B transport type-approvals and Section A directives requiring 3rd-party conformity.
  * **Annex III (Standalone Critical Use Cases):** Evaluates critical infrastructure, biometrics, HR/recruitment, essential services, and law enforcement.
  * **Article 6(3) Derogations:** Handles procedural/preparatory task exemptions and the mandatory profiling override.
* **Deployer Governance & FRIA (Art. 27):** Gates Fundamental Rights Impact Assessment requirements strictly to public bodies and private credit/insurance deployers using Annex III systems.
* **GPAI & Specific Transparency (Arts. 50–55):** Evaluates deepfake/synthetic content disclosures, chatbot interaction notices, and systemic risk criteria for General Purpose AI models.

---

## Logic Tree

```mermaid
flowchart TD
    Start(["AI System Assessment Intake"]) --> ScopeCheck{"In Scope under<br>Article 2?"}

    %% Scope Branch
    ScopeCheck -- "No / Excluded (Military, Pure R&D, Geo)" --> OutOfScope["⛔ Out of Statutory Scope"]
    ScopeCheck -- "Yes" --> Art5Check{"Article 5<br>Prohibited Practice?"}

    %% Article 5 Prohibited Branch
    Art5Check -- "Yes" --> Prohibited["🚨 UNACCEPTABLE RISK<br>Strict Market Prohibition"]

    %% High-Risk Branch
    Art5Check -- "No" --> HRCheck{"Article 6 & Annexes<br>High-Risk Triggers?"}

    HRCheck -- "Annex I Sec. B" --> HighRisk["⚠️ HIGH RISK<br>Chapter III Obligations"]
    HRCheck -- "Annex I Sec. A + 3rd Party" --> HighRisk
    HRCheck -- "Annex III + Significant Risk / Profiling" --> HighRisk

    HRCheck -- "Annex III + Narrow Derogation" --> Art63["ℹ️ Art. 6(3) Derogation<br>NCA Documentation & Notice"]
    HRCheck -- "Annex I Sec. A without 3rd Party" --> Art61["ℹ️ Art. 6(1) Product Exception"]
    HRCheck -- "No Annex Triggers" --> NonHR["Minimal / Standard Risk Track"]

    %% Value Chain Role Handover
    HighRisk --> HandoverCheck{"Deployer/Importer/Distributor<br>Rebranding or Modifying?"}
    HandoverCheck -- "Yes" --> Art25Mutation["⚠️ Article 25 Handover<br>Mutates Legal Role to PROVIDER"]
    HandoverCheck -- "No" --> DownstreamEval

    Art63 --> DownstreamEval
    Art61 --> DownstreamEval
    NonHR --> DownstreamEval
    Art25Mutation --> DownstreamEval

    %% Downstream Duties
    subgraph DownstreamEval [Governance & Transparency Evaluation]
        direction TB
        GPAICheck{"Provider + GPAI<br>Systemic Risk?"} -- "Yes" --> SystemicRisk["⚡ SYSTEMIC RISK<br>Arts. 51-55 Obligations"]
        GPAICheck -- "No" --> TranspCheck

        TranspCheck{"Article 50<br>Transparency Triggers?"} -- "Yes" --> LimitedRisk["🔵 LIMITED RISK<br>Disclosure & Watermarking"]
        TranspCheck -- "No" --> LiteracyCheck

        FRIACheck{"Deployer + Annex III<br>Public Body or Credit/Insurance?"} -- "Yes" --> FRIA["📜 Article 27 FRIA Duty"]

        LiteracyCheck["📖 Article 4 AI Literacy Baseline"]
    end

    DownstreamEval --> FinalReport(["📄 Automated PDF Compliance Report"])

    %% Styling
    classDef red fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#991b1b;
    classDef amber fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#92400e;
    classDef blue fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e40af;
    classDef green fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#166534;
    classDef purple fill:#f3e8ff,stroke:#9333ea,stroke-width:2px,color:#6b21a8;

    class Prohibited,OutOfScope red;
    class HighRisk,Art25Mutation amber;
    class LimitedRisk,Art63,Art61 blue;
    class SystemicRisk purple;
    class FinalReport green;
```

---

## Repository Structure

```text
├── app.py              # Streamlit interactive diagnostic frontend
├── logic/
│   └── rules.py        # Statutory rules engine & ComplianceContext pipeline
├── utils/
│   └── pdf.py          # FPDF2 compliance report & roadmap generator
├── requirements.txt    # Application dependencies
└── README.md           # Documentation

```

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/your-username/eu-ai-act-compliance-engine.git
cd eu-ai-act-compliance-engine

```

### 2. Install dependencies

```bash
pip install -r requirements.txt

```

### 3. Run the application

```bash
streamlit run app.py

```

---

## Tech Stack

* **Frontend:** [Streamlit](https://streamlit.io/)
* **Backend:** Python 3.10+
* **Executive PDF generation:** [FPDF2](https://pyfpdf.github.io/fpdf2/)



---

## Legal Disclaimer

This tool provides automated preliminary screening based on Regulation (EU) 2024/1689. It is intended for educational, portfolio, and diagnostic triage purposes only and does not constitute formal legal counsel.
