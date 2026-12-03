import streamlit as st
from datetime import date, datetime
import json

st.set_page_config(page_title="KID-METABO SMART", page_icon="🌈", layout="wide")

# ---------------- DESIGN ----------------
st.markdown(""" <style> @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap'); html, body, [class*="css"] {font-family:Nunito,sans-serif;} .stApp {background:linear-gradient(180deg,#f4fbff 0%,#fff9f1 100%);} h1,h2,h3 {color:#17324d;font-weight:900!important;} [data-testid="stSidebar"] {background:linear-gradient(180deg,#e4f7ff,#f1edff);} .hero {position:relative;overflow:hidden;padding:35px;border-radius:25px;color:white; background:linear-gradient(120deg,#22577a,#38a3a5,#80cfa9); box-shadow:0 12px 30px #22577a22;animation:fade .8s ease-out;} .hero h1,.hero h2,.hero p {color:white!important;} .hero h1 {font-size:clamp(2rem,5vw,3.5rem);} .hero-art {position:absolute;right:6%;top:12%;font-size:clamp(3rem,8vw,6rem); animation:bob 3s ease-in-out infinite;} @keyframes bob {0%,100%{transform:translateY(0) rotate(-4deg)}50%{transform:translateY(-13px) rotate(4deg)}} @keyframes fade {from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}} .bubble {display:inline-block;padding:8px 13px;margin:4px;border-radius:22px; background:#ffffff33;color:white;font-weight:900;} .feature {background:white;border:1px solid #e4edf4;border-radius:18px; padding:18px;min-height:145px;box-shadow:0 5px 16px #1e415a0c;} .feature .emoji {font-size:2rem;} .feature h3 {font-size:1.1rem;margin:5px 0;} .feature p {color:#536779;font-size:.94rem;} .banner {background:#e9f7f5;border-left:5px solid #38a3a5;padding:14px 18px;border-radius:14px;} </style> """, unsafe_allow_html=True)

# ---------------- SESSION DATA ----------------
for key, default in {
    "registration": {}, "consent": {}, "answers": {}, "measurements": {},
    "doctor_review": {}, "saved_reports": [], "active_case": "DEMO-001"
}.items():
    if key not in st.session_state:
        st.session_state[key] = default.copy() if isinstance(default, (dict, list)) else default

QUESTION_BANK = {
"Family and medical history": [
"Has a parent or sibling been diagnosed with type 2 diabetes?",
"Is there a family history of high blood pressure?",
"Is there a family history of high cholesterol?",
"Is there a family history of obesity?",
"Is there a family history of early cardiovascular disease?",
"Has the child ever had elevated blood glucose?",
"Has the child ever had abnormal cholesterol?",
"Does the child have a known endocrine or metabolic condition?",
"Does the child take any regular medication?",
"Has the child had a recent major illness or hospital admission?"],
"Nutrition and eating habits": [
"Does the child usually eat breakfast?",
"How often does the child eat fruit?",
"How often does the child eat vegetables?",
"How often does the child drink sugar-sweetened beverages?",
"How often does the child consume packaged sweet snacks?",
"How often does the child eat fast food or takeaway meals?",
"Does the child usually eat meals with family?",
"Does the child have regular meal times?",
"Does the child often eat while watching a screen?",
"Does the child have access to drinking water during the day?"],
"Physical activity": [
"How much time does the child spend in active play or exercise daily?",
"Does the child take part in organised sport?",
"Does the child walk or cycle for everyday journeys when safe?",
"Does the child have opportunities for active play after school?",
"Does the child spend long periods sitting without movement breaks?",
"Does the child enjoy at least one form of physical activity?",
"Are there barriers preventing physical activity?",
"Does the family participate in active recreation together?"],
"Sleep and screen use": [
"Does the child follow a consistent bedtime?",
"Does the child usually wake feeling rested?",
"Does the child have difficulty falling asleep?",
"Does the child snore frequently or have disturbed breathing during sleep?",
"Does the child use a screen close to bedtime?",
"How much recreational screen time does the child have daily?",
"Does screen use interrupt sleep, meals or activity?",
"Does the child have a screen-free period before sleep?"],
"Psychosocial and family environment": [
"Has the child experienced significant stress recently?",
"Does the child have a supportive home environment?",
"Has the child experienced bullying related to body size or appearance?",
"Does the child feel comfortable discussing health concerns?",
"Does the family have opportunities to prepare meals at home?",
"Does the family have access to affordable nutritious food?",
"Does the child have a safe place to play or exercise?",
"Are there cultural, financial or practical barriers to healthy routines?"],
"Clinical and developmental observations": [
"Has a healthcare professional expressed concern about the child's growth?",
"Has the child's weight changed noticeably over a short period?",
"Does the child report unusual thirst?",
"Does the child urinate much more frequently than usual?",
"Does the child experience unusual tiredness affecting daily activities?",
"Does the child report blurred vision or recurrent headaches?",
"Has the child developed dark, velvety skin patches around the neck or armpits?",
"Does the child have recurrent abdominal discomfort?",
"Has a healthcare professional measured the child's blood pressure?",
"Has the child had a recent routine pediatric health assessment?"]
}
TOTAL_QUESTIONS = sum(len(v) for v in QUESTION_BANK.values())

def case_data():
    return {
        "case_id": st.session_state.active_case,
        "registration": st.session_state.registration,
        "consent": st.session_state.consent,
        "questionnaire": st.session_state.answers,
        "measurements": st.session_state.measurements,
        "doctor_review": st.session_state.doctor_review
    }

def report_text():
    d = case_data()
    out = [
        "KID-METABO SMART — ASSESSMENT & CLINICIAN-REVIEW SUMMARY",
        "=" * 62, f"Generated: {datetime.now():%Y-%m-%d %H:%M}",
        f"Case reference: {d['case_id']}", "",
        "IMPORTANT: Research-stage prototype output. Not a diagnosis,",
        "medical certificate or treatment recommendation.", "",
        "REGISTRATION", json.dumps(d["registration"], indent=2, ensure_ascii=False),
        "", "CONSENT", json.dumps(d["consent"], indent=2, ensure_ascii=False),
        "", "QUESTIONNAIRE", json.dumps(d["questionnaire"], indent=2, ensure_ascii=False),
        "", "MEASUREMENTS", json.dumps(d["measurements"], indent=2, ensure_ascii=False),
        "", "DOCTOR REVIEW", json.dumps(d["doctor_review"], indent=2, ensure_ascii=False),
        "", "LIMITATIONS",
        "- Questionnaire responses are descriptive, not a validated risk score.",
        "- BMI alone does not classify weight status in children.",
        "- Pediatric interpretation needs age- and sex-specific references.",
        "- A clinician must independently assess the child.",
        "- This prototype has not been clinically validated."
    ]
    return "\n".join(out)

# ---------------- NAVIGATION ----------------
st.sidebar.markdown("## 🌈 KID-METABO SMART")
st.sidebar.caption("Pediatric metabolic-health research framework")
page = st.sidebar.radio("Explore the platform", [
    "🏡 Home", "🧭 10-Step Algorithm", "👨‍👩‍👧 Parent Portal",
    "🩺 Doctor Portal", "📝 Questionnaire", "📊 Calculations & Results",
    "🤖 AI Assistant", "📚 About the Research"
])
st.sidebar.divider()
st.sidebar.caption("Public demonstration: use fictional information only.")
st.sidebar.write(f"Case: **{st.session_state.active_case}**")

# ============================================================
# HOME
# ============================================================
if page == "🏡 Home":
    st.markdown(""" <div class="hero"> <div class="hero-art">🧒🏻🌱</div> <span class="bubble">GROW</span><span class="bubble">MOVE</span><span class="bubble">THRIVE</span> <h1>KID-METABO SMART</h1> <h2 style="font-size:1.35rem">Small steps. Stronger futures.</h2> <p>An AI-assisted digital framework for pediatric metabolic-risk screening and personalized family guidance in Kazakhstan.</p> </div>""", unsafe_allow_html=True)
    st.write("")
    st.markdown("### Welcome to a healthier-growth journey 🌈")
    st.write("A child's health is shaped by growth, nutrition, movement, sleep, family history "
             "and the environment. This platform brings these domains together in one research prototype.")
    cols = st.columns(4)
    for col, emoji, title, desc in zip(cols,
        ["🧩","📏","💡","🤝"],
        ["Understand","Measure","Explain","Connect"],
        ["Explore lifestyle and family information.",
         "Record anthropometry transparently.",
         "Explain structured findings clearly.",
         "Support family-clinician communication."]):
        with col:
            st.markdown(f"<div class='feature'><div class='emoji'>{emoji}</div>"
                        f"<h3>{title}</h3><p>{desc}</p></div>", unsafe_allow_html=True)
    st.write("")
    st.markdown("### Choose your space")
    p, d = st.columns(2)
    with p:
        st.markdown("<div class='feature'><div class='emoji'>👨‍👩‍👧</div><h3>Parent & caregiver</h3>"
                    "<p>Register a demo case, review consent information and complete the family questionnaire.</p></div>",
                    unsafe_allow_html=True)
        st.info("Use the Parent Portal in the navigation menu.")
    with d:
        st.markdown("<div class='feature'><div class='emoji'>🩺</div><h3>Doctor & healthcare professional</h3>"
                    "<p>Review information, record measurements and document clinical review.</p></div>",
                    unsafe_allow_html=True)
        st.info("Use the Doctor Portal in the navigation menu.")
    st.markdown("### How it works")
    st.progress(.2, text="Collect → Understand → Review → Explain → Follow up")
    st.success("The rules-based workflow and clinician review remain central. AI only explains supplied information.")

# ============================================================
# 10-STEP ALGORITHM
# ============================================================
elif page == "🧭 10-Step Algorithm":
    st.title("🧭 The 10-Step KID-METABO Workflow")
    st.write("Open each stage to understand its purpose and required input.")
    stages = [
        ("Registration", "Create a case reference and record caregiver contact details."),
        ("Parent / guardian consent", "Explain the project and record acknowledgement. Real research requires ethics-approved consent."),
        ("Child profile", "Record age, sex and relevant background information."),
        ("Parent questionnaire", f"Collect {TOTAL_QUESTIONS} structured items covering six domains."),
        ("Anthropometric assessment", "Record height, weight and optional waist measurement using standardized methods."),
        ("Transparent calculations", "Calculate BMI and optional waist-to-height ratio; never apply adult cutoffs to children."),
        ("Rules-based review", "Identify missing information and responses that warrant clinician attention."),
        ("AI-assisted explanation", "Generate plain-language explanations without making diagnoses."),
        ("Doctor review", "A qualified clinician independently reviews findings and records an assessment."),
        ("Family guidance and follow-up", "Document clinician-agreed next steps and provide a downloadable summary.")
    ]
    for i, (name, detail) in enumerate(stages, 1):
        with st.expander(f"STEP {i:02d} — {name}", expanded=(i == 1)):
            st.write(detail)
    done = [
        bool(st.session_state.registration),
        bool(st.session_state.consent.get("Consent recorded")),
        bool(st.session_state.answers),
        bool(st.session_state.measurements),
        bool(st.session_state.doctor_review)
    ]
    labels = ["Registration", "Consent", "Questionnaire", "Measurements", "Doctor review"]
    count = sum(done)
    st.markdown("### Case completion tracker")
    st.progress(count / len(done), text=f"{count} of 5 core records completed")
    for label, flag in zip(labels, done):
        st.write(("✅ " if flag else "⬜ ") + label)

# ============================================================
# PARENT PORTAL
# ============================================================
elif page == "👨‍👩‍👧 Parent Portal":
    st.title("👨‍👩‍👧 Parent & Caregiver Portal")
    st.markdown("<div class='banner'>A welcoming space for families. For this public demo, use fictional details only.</div>",
                unsafe_allow_html=True)
    st.subheader("1. Family registration")
    with st.form("registration"):
        a, b = st.columns(2)
        with a:
            caregiver = st.text_input("Parent / guardian name")
            relation = st.selectbox("Relationship to child", ["Mother","Father","Guardian","Other"])
            child_label = st.text_input("Child initials or demo label (not full name)")
            age = st.number_input("Child age (years)", 5, 17, 10)
        with b:
            email = st.text_input("Contact email (optional; demo only)")
            case = st.text_input("Case reference", value=st.session_state.active_case)
            sex = st.selectbox("Sex for growth-reference selection", ["Female","Male","Not specified"])
            region = st.selectbox("Region", ["Almaty","Astana","Shymkent","Other / Prefer not to say"])
        save_reg = st.form_submit_button("Save registration", use_container_width=True)
    if save_reg:
        st.session_state.registration = {
            "Caregiver": caregiver, "Relationship": relation, "Child demo label": child_label,
            "Age": age, "Contact email": email, "Case reference": case, "Sex for reference": sex,
            "Region": region, "Registration date": str(date.today())
        }
        st.session_state.active_case = case or "DEMO-001"
        st.success("Registration saved in this session.")

    st.divider()
    st.subheader("2. Parent / guardian consent acknowledgement")
    st.write("This is a demonstration form, not an approved research consent document. "
             "Real child research requires institutional ethics approval and approved parent consent / child assent.")
    with st.form("consent"):
        read = st.checkbox("I have read the project information and understand its purpose.")
        voluntary = st.checkbox("I understand participation in future research is voluntary.")
        limits = st.checkbox("I understand this prototype does not diagnose or treat children.")
        demo = st.checkbox("I understand that public demonstrations must use fictional data.")
        adult_name = st.text_input("Parent / guardian name for demo acknowledgement")
        save_consent = st.form_submit_button("Record demo acknowledgement", use_container_width=True)
    if save_consent:
        if all([read, voluntary, limits, demo]) and adult_name.strip():
            st.session_state.consent = {
                "Consent recorded": True, "Adult acknowledging (demo)": adult_name,
                "Information understood": True, "Voluntary participation understood": True,
                "Limitations understood": True, "Fictional data condition understood": True,
                "Date": str(date.today())
            }
            st.success("Demo acknowledgement saved in this session.")
        else:
            st.error("Confirm all statements and enter the adult's name.")
    st.divider()
    st.subheader("3. Family questionnaire")
    st.write(f"The questionnaire contains {TOTAL_QUESTIONS} questions. Open the Questionnaire section from the navigation menu.")
    if st.session_state.registration:
        st.success(f"Current case: {st.session_state.active_case}")

# ============================================================
# DOCTOR PORTAL
# ============================================================
elif page == "🩺 Doctor Portal":
    st.title("🩺 Doctor / Healthcare Professional Portal")
    st.markdown("<div class='banner'>A structured review workspace for qualified healthcare professionals. "
                "Entries are temporary in this prototype.</div>", unsafe_allow_html=True)
    st.subheader("Case information")
    if st.session_state.registration:
        st.json(st.session_state.registration)
    else:
        st.info("No registration has been saved. Create a demo case in the Parent Portal.")
    st.subheader("Clinician review form")
    with st.form("doctor_review"):
        doctor = st.text_input("Clinician name / identifier (demo)")
        role = st.selectbox("Professional role", ["Pediatrician","Family physician","Nurse","Research reviewer","Other"])
        status = st.selectbox("Review status", [
            "Not yet reviewed", "Reviewed — no immediate concern documented",
            "Further clinical assessment considered appropriate", "Urgent assessment advised"
        ])
        notes = st.text_area("Clinician notes (independent clinical assessment)")
        plan = st.text_area("Clinician-directed investigations / follow-up")
        followup = st.date_input("Suggested follow-up date", value=date.today())
        save_review = st.form_submit_button("Save clinician review", use_container_width=True)
    if save_review:
        st.session_state.doctor_review = {
            "Clinician": doctor, "Role": role, "Review status": status,
            "Clinical notes": notes, "Clinician-directed follow-up": plan,
            "Suggested follow-up": str(followup), "Review date": str(date.today())
        }
        st.success("Clinician review saved for this session.")
    st.subheader("Information available")
    st.write(f"Questionnaire sections completed: {len(st.session_state.answers)}")
    if st.session_state.measurements:
        st.json(st.session_state.measurements)
    else:
        st.caption("No measurements saved yet.")

# ============================================================
# QUESTIONNAIRE — 60 ITEMS
# ============================================================
elif page == "📝 Questionnaire":
    st.title("📝 Family Lifestyle & Health Questionnaire")
    st.write(f"**{TOTAL_QUESTIONS} questions** across six domains. Responses are descriptive and do not produce a validated risk score.")
    options = ["Never / No","Rarely","Sometimes","Often","Always","Yes","No","Not sure","Prefer not to answer","Not applicable"]
    with st.form("full_questionnaire"):
        answers = {}
        for section, questions in QUESTION_BANK.items():
            st.markdown(f"### {section}")
            section_answers = {}
            for n, q in enumerate(questions, 1):
                section_answers[q] = st.selectbox(f"{n}. {q}", options, key=f"answer_{section}_{n}")
            answers[section] = section_answers
            st.divider()
        extra = st.text_area("Optional additional context (no identifying details)")
        save_answers = st.form_submit_button("Save all questionnaire responses", use_container_width=True)
    if save_answers:
        answers["Additional context"] = {"Caregiver note": extra}
        st.session_state.answers = answers
        st.success(f"Saved {TOTAL_QUESTIONS} responses in this session.")
    if st.session_state.answers:
        st.subheader("Saved response overview")
        for section, values in st.session_state.answers.items():
            with st.expander(section):
                for q, ans in values.items():
                    st.write(f"**{q}** — {ans}")

# ============================================================
# CALCULATIONS AND REPORTS
# ============================================================
elif page == "📊 Calculations & Results":
    st.title("📊 Anthropometry, Calculations & Results")
    st.write("Enter measurements obtained using standardized methods.")
    with st.form("measurements"):
        a, b = st.columns(2)
        with a:
            age = st.number_input("Age (completed years)", 5, 17, 10)
            sex = st.selectbox("Sex for pediatric reference", ["Female","Male"])
            height = st.number_input("Height (cm)", 50.0, 220.0, 140.0, step=.1)
            weight = st.number_input("Weight (kg)", 10.0, 200.0, 35.0, step=.1)
        with b:
            waist = st.number_input("Waist circumference (cm; optional)", 0.0, 200.0, 0.0, step=.1)
            sbp = st.number_input("Systolic BP (mmHg; optional)", 0, 250, 0)
            dbp = st.number_input("Diastolic BP (mmHg; optional)", 0, 150, 0)
            measured = st.date_input("Measurement date", value=date.today())
        entered_by = st.selectbox("Measurements entered by", ["Healthcare professional","Parent / caregiver","Research team","Demo"])
        calculate = st.form_submit_button("Calculate and save", use_container_width=True)
    if calculate:
        if height <= 0 or weight <= 0:
            st.error("Height and weight must be greater than zero.")
        else:
            bmi = weight / ((height / 100) ** 2)
            whtr = waist / height if waist > 0 else None
            st.session_state.measurements = {
                "Age (years)": age, "Sex for reference": sex, "Height (cm)": height,
                "Weight (kg)": weight, "BMI (kg/m²)": round(bmi, 2),
                "Waist circumference (cm)": waist if waist else "Not entered",
                "Waist-to-height ratio": round(whtr, 3) if whtr is not None else "Not calculated",
                "Systolic BP (mmHg)": sbp if sbp else "Not entered",
                "Diastolic BP (mmHg)": dbp if dbp else "Not entered",
                "Measurement date": str(measured), "Entered by": entered_by
            }
            st.success("Calculations saved in this session.")
    if st.session_state.measurements:
        m = st.session_state.measurements
        x, y, z = st.columns(3)
        x.metric("BMI", f"{m['BMI (kg/m²)']:.2f} kg/m²")
        y.metric("Height", f"{m['Height (cm)']} cm")
        z.metric("Weight", f"{m['Weight (kg)']} kg")
        st.latex(r"\mathrm{BMI}=\frac{\mathrm{Weight\ (kg)}}{\mathrm{Height\ (m)}^2}")
        if isinstance(m["Waist-to-height ratio"], float):
            st.metric("Waist-to-height ratio", f"{m['Waist-to-height ratio']:.3f}")
            st.caption("Pediatric interpretation requires an appropriate validated reference and standardized measurement.")
        st.warning("Children's BMI requires age- and sex-specific pediatric growth references. "
                   "This prototype does not calculate WHO BMI-for-age z-scores or assign weight categories. "
                   "Do not use adult BMI cutoffs for children.")
        st.markdown("### Transparent data-completeness prompts")
        prompts = []
        if not st.session_state.answers: prompts.append("Questionnaire has not been completed.")
        if not st.session_state.consent.get("Consent recorded"): prompts.append("Demo consent acknowledgement not recorded.")
        if m["Waist circumference (cm)"] == "Not entered": prompts.append("Waist circumference unavailable.")
        if m["Systolic BP (mmHg)"] == "Not entered": prompts.append("Blood pressure unavailable; no BP interpretation is possible.")
        if not prompts: prompts.append("Core data fields are present. This does not establish absence of clinical risk.")
        for item in prompts: st.write("• " + item)
        st.markdown("### Save and download report")
        report = report_text()
        if st.button("Save report in this session", use_container_width=True):
            st.session_state.saved_reports.append({
                "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "case": st.session_state.active_case, "report": report
            })
            st.success("Report saved for this session. It may not persist after the session ends.")
        st.download_button("⬇️ Download assessment & clinician-review report",
            data=report, file_name=f"KID_METABO_{st.session_state.active_case}_report.txt",
            mime="text/plain", use_container_width=True)
    if st.session_state.saved_reports:
        st.markdown("### Reports saved during this session")
        for i, item in enumerate(st.session_state.saved_reports, 1):
            with st.expander(f"Report {i} — {item['case']} — {item['created']}"):
                st.download_button(f"Download saved report {i}", item["report"],
                    file_name=f"KID_METABO_saved_report_{i}.txt", mime="text/plain", key=f"saved_{i}")

# ============================================================
# AI ASSISTANT — EXPLANATION ONLY, NO DIAGNOSIS
# ============================================================
elif page == "🤖 AI Assistant":
    st.title("🤖 AI Assistant")
    st.write("Choose an explanation style. The assistant can explain information and identify data gaps, "
             "but it cannot diagnose a child or make treatment decisions.")
    audience = st.radio("Explanation style",
        ["Parent / caregiver explanation","Clinician-oriented summary"], horizontal=True)
    if not st.session_state.answers and not st.session_state.measurements:
        st.info("Complete the questionnaire or enter measurements first.")
    else:
        question = st.text_area("What would you like explained?",
            placeholder="Summarise reported lifestyle information and list questions a clinician may wish to clarify.")
        if st.button("Generate explanation", use_container_width=True):
            if not question.strip():
                st.error("Please enter a question.")
            else:
                try:
                    from google import genai
                    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
                    model = st.secrets.get("GEMINI_MODEL", "gemini-2.5-flash")
                    style = ("Use simple, supportive, non-stigmatising language for a parent."
                             if audience.startswith("Parent") else
                             "Use concise clinical-support language. Separate reported facts, missing data and questions for clinician review.")
                    prompt = f""" You are an educational explanation assistant in a pediatric research prototype. {style} STRICT RULES: - Never provide a provisional or definitive diagnosis. - Do not classify weight status from BMI alone or apply adult BMI cutoffs. - Do not invent pediatric growth z-scores. - Do not interpret blood pressure without validated pediatric standards. - Do not prescribe medicines, supplements, restrictive diets or calorie targets. - You may identify reported symptoms or missing information that warrant clinician review. - Do not invent missing patient information. - Do not include identifying personal information in your response. - State that a qualified clinician must assess the child. STRUCTURED INFORMATION: {json.dumps(case_data(), ensure_ascii=False, default=str)} USER REQUEST: {question} """
                    with st.spinner("Preparing explanation..."):
                        response = client.models.generate_content(model=model, contents=prompt)
                    st.markdown("### AI-generated explanation")
                    st.write(response.text or "The AI service returned an empty response.")
                    st.caption("Educational explanation only. Not a diagnosis or treatment plan.")
                except KeyError:
                    st.error("Gemini is not connected yet. Add GEMINI_API_KEY in Streamlit app Secrets after deployment.")
                except Exception as exc:
                    st.error("The AI service could not respond. Check the API key, model name and connection.")
                    st.caption(str(exc))

# ============================================================
# ABOUT THE RESEARCH
# ============================================================
elif page == "📚 About the Research":
    st.title("📚 About the Research")
    st.header("Research title")
    st.write("**KID-METABO SMART: Development of an AI-Assisted Digital Framework for Pediatric "
             "Metabolic-Risk Screening and Personalized Family Guidance in Kazakhstan.**")
    st.header("Research aim")
    st.write("To develop a culturally adaptable digital framework integrating lifestyle questionnaire findings, "
             "standardized pediatric anthropometry and clinician-led assessment to support personalized family "
             "guidance and appropriate clinical referral.")
    st.header("Specific objectives")
    for item in [
        "Identify relevant lifestyle, family-history and environmental factors.",
        "Develop a structured parent-assisted questionnaire for children aged 5–17 years.",
        "Integrate transparent anthropometric calculations and appropriate pediatric reference standards in future development.",
        "Design a ten-stage workflow connecting family-reported information with clinician review.",
        "Explore AI-assisted explanation while preserving clinician oversight.",
        "Plan expert review, usability testing and future clinical validation."
    ]: st.markdown("- " + item)
    st.header("Proposed methodology")
    st.write("This is a digital framework and prototype-development project. Proposed stages include literature review, "
             "variable selection, questionnaire development, algorithm design, software prototyping, expert review "
             "and planning for future validation. Research involving children requires institutional ethics approval "
             "and approved parent consent / child assent procedures before recruitment or data collection.")
    st.header("Ethics, privacy and limitations")
    st.write("This is a **research-stage educational prototype**, not a validated diagnostic tool or medical device. "
             "It must not be used to diagnose or treat children. Use fictional data in public demonstrations. "
             "Entries are stored in temporary Streamlit session state, not a secure longitudinal patient-record system. "
             "The questionnaire is not a validated risk score. BMI-for-age z-score calculation and validated pediatric "
             "blood-pressure interpretation are not implemented. AI explanations may be inaccurate and require professional review.")
    st.header("Future development")
    st.write("Future work may include validated pediatric growth references, age- and sex-aware standards, expert-panel "
             "review, usability testing, privacy and security assessment, secure database architecture and prospective "
             "validation following ethics approval.")
    st.divider()
    st.header("Research team")
    st.markdown("### Research by")
    st.markdown("**SHAH PEERZADA FURQAN AHMAD**")
    st.write("Student, 3rd Course")
    st.write("Asfendiyarov Kazakh National Medical University")
    st.write("Email: shahfurqan008@gmail.com")
    st.write("Instagram: @_furqan_1")
    st.markdown("### Research supervisor")
    st.markdown("**BISSEMBAYEVA ASSEL MARATOVNA**")
    st.write("Email: Bisembayeva.a@kaznmu.kz")

st.divider()
st.caption("KID-METABO SMART • Pediatric metabolic-health research framework • Use synthetic information for demonstrations.")
