KID-METABO SMART

A Streamlit research-stage prototype for pediatric lifestyle assessment, transparent non-AI BMI calculation, descriptive clinical workflow and optional Gemini-generated educational explanations.

Included modules

Home — project overview and safety notice.
Working Algorithm — seven-stage workflow and proposed pathways.
Questionnaire — parent-assisted lifestyle and family-context questionnaire.
Calculations (No AI) — BMI calculation only; no pediatric BMI-for-age classification is generated.
Gemini AI — optional explanations from structured, non-identifiable information.
About the Project — aim, objectives, methodology, evidence and limitations.
Run locally

Install Python 3.10 or later.

Open a terminal in this folder.

Install dependencies:

pip install -r requirements.txt

Start the app:

streamlit run app.py

Configure Gemini

Create .streamlit/secrets.toml locally (this file is ignored by Git) with:

GEMINI_API_KEY = "YOUR_API_KEY"
GEMINI_MODEL = "gemini-2.5-flash"
For Streamlit Community Cloud, open the deployed app's Settings -> Secrets and add the same two entries there. Never place a real API key in app.py, README, screenshots or GitHub commits. The model name may need to be updated based on the models enabled for your Google AI Studio project.

Deploy on Streamlit Community Cloud

Push this folder's files to a GitHub repository.
Sign in at https://share.streamlit.io/ using GitHub.
Select New app.
Choose the repository, branch main, and main file path app.py.
Deploy.
Add Gemini credentials under app Settings -> Secrets if you want the AI module enabled.
Scientific and safety limitations

This is a research-stage demonstration, not a validated clinical tool or medical device.
The initial scope is ages 5–17. It does not support children under five.
BMI is calculated from weight and height. This prototype does not calculate WHO BMI-for-age z-scores or assign pediatric weight categories. A verified reference implementation and data must be added and validated before such interpretation is displayed.
The descriptive rules summary is not a validated risk score, diagnostic algorithm or urgency triage tool.
Gemini is only an explanation layer. It must not diagnose, classify, prescribe or change the rules summary.
Use fictional data in public demonstrations. Do not enter identifiable child health data.
Real-world research involving children requires appropriate ethics approval, consent/assent, data protection and clinical oversight.
Project structure

kid-metabo-smart/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── secrets.toml.example
└── core/
    ├── __init__.py
    ├── assessment.py
    ├── content.py
    └── gemini.py
