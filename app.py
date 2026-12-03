import streamlit as st
from core.assessment import (
    bmi_value, validate_measurements, summarize_questionnaire,
    build_rules_summary, make_ai_payload
)
from core.gemini import generate_explanation
from core.content import PROJECT_AIM, DISCLAIMER, REFERENCES

st.set_page_config(
    page_title="KID-METABO SMART",
    page_icon="🧒",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(""" <style> .main .block-container {max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem;} .hero {padding: 2rem 2.2rem; border-radius: 18px; background: linear-gradient(120deg,#102a43,#147d83); color: white; margin-bottom: 1.2rem;} .hero h1 {color:white; font-size:2.35rem; margin-bottom:.35rem;} .hero p {color:#e6fffb; font-size:1.05rem;} .small-muted {color:#627d98; font-size:.9rem;} div[data-testid="stMetric"] {background:#f4f8fb; padding: .8rem; border-radius: 12px;} .notice {background:#fff8e6; border-left:5px solid #e0a526; padding: .9rem 1rem; border-radius:8px;} </style> """, unsafe_allow_html=True)

PAGES = [
    "Home",
    "Working Algorithm",
    "Questionnaire",
    "Calculations (No AI)",
    "Gemini AI",
    "About the Project",
]
if "questionnaire" not in st.session_state:
    st.session_state.questionnaire = {}
if "measurement" not in st.session_state:
    st.session_state.measurement = {}
if "rules" not in st.session_state:
    st.session_state.rules = None

with st.sidebar:
    st.markdown("## 🧒 KID-METABO SMART")
    st.caption("Pediatric metabolic-risk screening framework")
    page = st.radio("NAVIGATION", PAGES, label_visibility="collapsed")
    st.divider()
    st.caption("Research-stage demonstration prototype")
    st.caption("Version 1.0")

def page_header(title, subtitle):
    st.title(title)
    st.caption(subtitle)
    st.divider()

def home():
    st.markdown(""" <div class="hero"> <h1>KID-METABO SMART</h1> <p>Understand. Assess. Guide.</p> <p>An AI-assisted digital framework connecting lifestyle assessment, pediatric growth information, transparent rules-based pathways and family-centred educational explanations.</p> </div> """, unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Core modules", "6")
    c2.metric("Initial prototype age scope", "5–17 years")
    c3.metric("Clinical decision-maker", "Clinician")
    st.subheader("Why this framework?")
    st.write(
        "A child's growth and metabolic-health context cannot be understood from "
        "one measurement alone. Dietary patterns, physical activity, sleep, family "
        "history, psychosocial wellbeing, environment and clinical findings may all "
        "be relevant. KID-METABO SMART proposes a structured way to collect and "
        "organise this information for clinician review and understandable family guidance."
    )
    st.subheader("The six connected modules")
    cards = [
        ("01 · Home", "Project overview, purpose and safeguards."),
        ("02 · Working Algorithm", "Seven-stage workflow and proposed clinical pathways."),
        ("03 · Questionnaire", "Parent-assisted lifestyle and family context assessment."),
        ("04 · Calculations (No AI)", "Transparent BMI calculation and growth-reference guidance."),
        ("05 · Gemini AI", "Optional explanations from structured, non-identifiable information."),
        ("06 · About the Project", "Aim, methodology, evidence, ethics and limitations."),
    ]
    cols = st.columns(3)
    for i, (title, desc) in enumerate(cards):
        with cols[i % 3]:
            st.info(f"**{title}**\n\n{desc}")
    st.subheader("How the modules connect")
    st.markdown(""" **Questionnaire → Measurements → Non-AI calculations → Rules-based pathway → Optional Gemini explanation → Clinician review and follow-up** """)
    st.warning(DISCLAIMER)
    st.caption("Use fictional demonstration cases only in this public prototype. Do not enter identifiable child health information.")

def algorithm():
    page_header("Working Algorithm", "A transparent workflow: clinical rules organise the assessment; AI is limited to explanation.")
    st.markdown("### Seven stages")
    stages = [
        ("1. Eligibility and consent", "Prototype scope: children aged 5–17. A real study requires ethics approval, parental consent and child assent as appropriate. Use a research code, not a name."),
        ("2. Parent-assisted questionnaire", "Collect lifestyle, family, environmental, psychosocial and relevant clinical context. Answers are descriptive and are not converted into an unvalidated total risk score."),
        ("3. Standardised measurements", "Record date of birth, measurement date, sex used by the selected growth reference, height and weight. Follow a documented measurement protocol."),
        ("4. Non-AI calculations", "Calculate BMI from valid height and weight. Pediatric interpretation requires age- and sex-specific growth-reference data; adult BMI thresholds must not be used."),
        ("5. Rules-based pathway", "Apply only pre-specified, evidence-reviewed criteria. Symptoms or clinician concern can override routine pathways. This prototype's prompts are educational and not a validated clinical triage algorithm."),
        ("6. Gemini explanation", "Gemini may explain supplied structured findings in plain language. It must not independently diagnose, calculate growth status, prescribe or change the pathway."),
        ("7. Clinician review and follow-up", "A qualified clinician reviews context, decides whether assessment or referral is needed, and agrees any follow-up. Human judgement remains essential."),
    ]
    for title, detail in stages:
        with st.expander(title, expanded=True):
            st.write(detail)
    st.markdown("### Proposed pathway categories")
    data = [
        ("Lifestyle prevention", "Healthy growth interpretation, with opportunities for positive family health habits."),
        ("Clinical review", "A growth or history finding merits review in the child's clinical context."),
        ("Comprehensive assessment", "A clinician may consider a broader assessment based on the full history and examination."),
        ("Specialist consideration", "Complex findings or suspected comorbidity may warrant specialist input."),
        ("Clinical concern / override", "Concerning symptoms or abnormal findings take priority over routine educational advice."),
    ]
    for name, desc in data:
        st.markdown(f"**{name}** — {desc}")
    st.error("Safety principle: this prototype does not generate a diagnosis, validated risk category, laboratory order or treatment recommendation.")

def questionnaire():
    page_header("Parent-Assisted Questionnaire", "A demonstration instrument for lifestyle and family context. Answer using a typical week unless stated otherwise.")
    st.info("Use fictional data for demonstrations. This questionnaire is a draft for expert review and cultural/language adaptation; it is not a validated instrument.")
    with st.form("parent_questionnaire"):
        st.subheader("A. Child profile")
        age = st.number_input("Child's age (years)", min_value=5, max_value=17, value=10, step=1)
        sex = st.selectbox("Sex category required by the chosen growth reference", ["Female", "Male", "Not provided / discuss with clinician"])
        st.subheader("B. Family and medical history")
        fam_diabetes = st.selectbox("Family history of type 2 diabetes", ["No known history", "Yes", "Not sure"])
        fam_obesity = st.selectbox("Family history of obesity", ["No known history", "Yes", "Not sure"])
        fam_bp = st.selectbox("Family history of hypertension or dyslipidemia", ["No known history", "Yes", "Not sure"])
        st.subheader("C. Dietary habits")
        sugary = st.selectbox("Sugar-sweetened drinks", ["Never/rarely", "1–2 days/week", "3–5 days/week", "Daily"])
        fruitveg = st.selectbox("Fruit and vegetable intake", ["Usually included daily", "Some days", "Rarely", "Not sure"])
        breakfast = st.selectbox("Breakfast pattern", ["Most days", "Some days", "Rarely / never"])
        fastfood = st.selectbox("Fast food / takeaway meals", ["Rarely", "About once/week", "Several times/week"])
        st.subheader("D. Physical activity and sedentary behaviour")
        activity = st.selectbox("Enjoyable active play, sport or moderate-to-vigorous activity", ["Daily", "3–5 days/week", "1–2 days/week", "Rarely"])
        sitting = st.selectbox("Long periods of sitting or recreational screen use", ["Rarely", "Some days", "Most days", "Not sure"])
        st.subheader("E. Sleep")
        sleep = st.selectbox("Sleep routine", ["Regular and generally adequate", "Sometimes irregular", "Often irregular", "Not sure"])
        snoring = st.selectbox("Habitual loud snoring or breathing concerns during sleep", ["No", "Yes", "Not sure"])
        st.subheader("F. Psychosocial and clinical context")
        wellbeing = st.selectbox("Any concerns about bullying, stress or body image?", ["No concern reported", "Some concern", "Significant concern", "Prefer not to say"])
        symptoms = st.multiselect("Any current concerns to discuss with a clinician?", [
            "Excessive thirst or urination", "Unexplained rapid weight change",
            "Marked fatigue", "Breathing or sleep-related concern",
            "Eating restriction, bingeing or purging concern",
            "Other concern", "None reported"
        ], default=[])
        meds = st.selectbox("Regular medicines that may affect weight or appetite", ["No", "Yes", "Not sure"])
        submitted = st.form_submit_button("Save questionnaire responses", type="primary")
    if submitted:
        answers = {
            "age": age, "sex_reference": sex,
            "family_diabetes": fam_diabetes, "family_obesity": fam_obesity, "family_bp_lipids": fam_bp,
            "sugary_drinks": sugary, "fruit_vegetables": fruitveg, "breakfast": breakfast, "fast_food": fastfood,
            "physical_activity": activity, "sedentary_time": sitting, "sleep": sleep, "snoring": snoring,
            "psychosocial": wellbeing, "clinical_concerns": symptoms, "medications": meds,
        }
        st.session_state.questionnaire = answers
        st.success("Responses saved in this browser session only. They are not stored in a patient database.")
    if st.session_state.questionnaire:
        st.subheader("Saved response summary")
        st.json(st.session_state.questionnaire)
        st.caption("This summary is available to the other modules during this session. Refreshing or ending the session may clear it.")

def calculations():
    page_header("Calculations Without AI", "A transparent calculator. Gemini is not involved in any arithmetic.")
    st.info("BMI is a screening measurement, not a diagnosis. For children, BMI must be interpreted against an age- and sex-specific pediatric growth reference.")
    q = st.session_state.questionnaire
    default_age = int(q.get("age", 10)) if q else 10
    default_sex = q.get("sex_reference", "Not provided / discuss with clinician") if q else "Not provided / discuss with clinician"
    with st.form("measurements"):
        st.subheader("Measurement inputs")
        c1, c2 = st.columns(2)
        with c1:
            age = st.number_input("Age at measurement (years)", min_value=5.0, max_value=17.99, value=float(default_age), step=0.1)
            sex = st.selectbox("Sex category for selected growth reference", ["Female", "Male", "Not provided / cannot interpret"], index=["Female","Male","Not provided / cannot interpret"].index(default_sex) if default_sex in ["Female","Male","Not provided / cannot interpret"] else 2)
        with c2:
            weight = st.number_input("Weight (kg)", min_value=0.0, max_value=250.0, value=30.0, step=0.1)
            height_cm = st.number_input("Height (cm)", min_value=0.0, max_value=220.0, value=135.0, step=0.1)
        measured_on = st.date_input("Measurement date")
        dob_known = st.checkbox("Age above is calculated from a verified date of birth", value=False)
        submitted = st.form_submit_button("Calculate BMI", type="primary")
    if submitted:
        errors = validate_measurements(weight, height_cm, age, sex, dob_known)
        if errors:
            for e in errors:
                st.error(e)
        else:
            bmi = bmi_value(weight, height_cm)
            result = {"age_years": age, "sex_reference": sex, "weight_kg": weight,
                      "height_cm": height_cm, "measurement_date": measured_on.isoformat(),
                      "bmi": round(bmi, 2), "growth_reference": "WHO 2007 BMI-for-age (5–19 years) — z-score not calculated in this prototype"}
            st.session_state.measurement = result
            st.metric("Calculated BMI (kg/m²)", f"{bmi:.2f}")
            st.success("BMI calculation completed.")
            st.warning("No pediatric BMI-for-age z-score or category has been calculated. A verified WHO reference implementation and reference data are required before making that interpretation.")
            st.markdown("**Formula**")
            st.latex(r"BMI = \\frac{weight\\ (kg)}{height\\ (m)^2}")
            st.json(result)
    if st.session_state.measurement:
        st.subheader("Current session measurement")
        st.json(st.session_state.measurement)
    st.markdown("### Growth-reference note")
    st.write("For the proposed 5–17-year age scope, the project intends to use the WHO 2007 BMI-for-age reference for ages 5–19. The familiar WHO thresholds are based on z-scores: overweight above +1 SD and obesity above +2 SD. This website version does not calculate those z-scores; do not infer a category from the BMI number alone.")
    st.markdown("[WHO BMI-for-age reference](https://www.who.int/tools/growth-reference-data-for-5to19-years/indicators/bmi-for-age/)")

def gemini_page():
    page_header("Gemini AI Explanation", "Optional language-generation layer. The rules and calculations remain independent of AI.")
    st.warning("Do not enter names, addresses, dates of birth, contact details, medical-record numbers or identifiable patient information. Use fictional or non-identifiable demonstration summaries only.")
    q_summary = summarize_questionnaire(st.session_state.questionnaire)
    m = st.session_state.measurement
    rules = build_rules_summary(st.session_state.questionnaire, m)
    st.subheader("Structured information available to Gemini")
    st.write("Questionnaire summary")
    st.json(q_summary if q_summary else {"status": "No questionnaire submitted in this session"})
    st.write("Measurement summary")
    st.json(m if m else {"status": "No measurements calculated in this session"})
    st.write("Rules-engine summary")
    st.json(rules)
    language = st.selectbox("Explanation language", ["English", "Kazakh", "Russian"])
    if st.button("Generate educational explanation with Gemini", type="primary"):
        if not st.session_state.questionnaire and not m:
            st.error("Complete the questionnaire or enter measurements first.")
        else:
            payload = make_ai_payload(q_summary, m, rules, language)
            with st.spinner("Generating explanation..."):
                result, error = generate_explanation(payload)
            if error:
                st.error(error)
                st.info("Check that the Gemini API key is configured in Streamlit secrets. You can still demonstrate all non-AI modules without Gemini.")
            else:
                st.subheader("Gemini-generated draft")
                st.markdown(result)
                st.caption("AI-generated educational text only. It may be incomplete or incorrect and requires human review.")
    st.markdown("### AI boundaries")
    st.markdown(""" - Does not diagnose obesity, diabetes, metabolic syndrome or insulin resistance. - Does not independently calculate BMI or growth z-scores. - Does not assign or change the rules-engine pathway. - Does not prescribe medicines, supplements or restrictive diets. - Must direct concerning symptoms to clinician assessment. - If information is missing, it must say so rather than inventing values. """)

def about():
    page_header("About the Project", "Research rationale, development plan, evidence base and limitations.")
    st.subheader("Research aim")
    st.write(PROJECT_AIM)
    st.subheader("Objectives")
    objectives = [
        "Identify relevant behavioural, family and clinical context factors for pediatric metabolic-risk assessment.",
        "Develop a parent-assisted questionnaire with clear recall periods and culturally adaptable wording.",
        "Integrate standardized pediatric anthropometric measurements.",
        "Design an evidence-informed, transparent clinician-led assessment pathway.",
        "Use Gemini only to explain structured findings and provide general educational language.",
        "Evaluate feasibility, usability, output quality and safety before any clinical validation.",
    ]
    for x in objectives:
        st.markdown(f"- {x}")
    st.subheader("Proposed methodology")
    phases = [
        ("Phase 1 · Evidence review", "Review WHO, AAP and relevant Kazakhstan guidance; define intended use and scope."),
        ("Phase 2 · Questionnaire development", "Draft domains and items, specify recall periods, obtain expert review and conduct cognitive interviews."),
        ("Phase 3 · Prototype development", "Build the Streamlit interface, transparent calculations and rules layer."),
        ("Phase 4 · Technical and AI testing", "Use fictional test cases, missing-data cases, red-flag scenarios and prompt-injection attempts."),
        ("Phase 5 · Feasibility evaluation", "Subject to ethics approval and appropriate consent/assent, evaluate usability, completion and acceptability."),
        ("Phase 6 · Future validation", "Plan prospective clinical validation with an appropriate reference standard and sample-size justification."),
    ]
    for title, desc in phases:
        with st.expander(title):
            st.write(desc)
    st.subheader("Evidence and references to consult")
    for ref in REFERENCES:
        st.markdown(f"- {ref}")
    st.subheader("Ethics, privacy and limitations")
    st.write("This is a research-stage educational prototype, not a validated screening instrument, diagnostic tool, medical device or substitute for clinical judgement. Clinical deployment requires local guideline review, expert validation, information-security review and regulatory/ethics assessment as applicable. Real child data must not be entered into this public demo.")
    st.subheader("Project information")
    st.write("Project: KID-METABO SMART")
    st.write("Platform: Python + Streamlit; optional Google Gemini API")
    st.write("Status: Initial prototype")
    st.caption("Add confirmed author, institution, supervisor and contact details before formal competition submission.")

if page == "Home":
    home()
elif page == "Working Algorithm":
    algorithm()
elif page == "Questionnaire":
    questionnaire()
elif page == "Calculations (No AI)":
    calculations()
elif page == "Gemini AI":
    gemini_page()
elif page == "About the Project":
    about()
