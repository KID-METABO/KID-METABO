import streamlit as st
from datetime import date, datetime
import json
import math
import os
import sqlite3

st.set_page_config(page_title="KID-METABO SMART", page_icon="👶🏻", layout="wide")

# ============================================================
# KID-METABO SMART — SYNTHETIC DEMONSTRATION BUILD
# The 90 prefilled answers below are fictional and embedded in
# the source code. They are not collected from a real child.
# ============================================================

st.markdown(""" <style> @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap'); html, body, [class*="css"] {font-family:Nunito,sans-serif;} .stApp {background:linear-gradient(180deg,#f4fbff 0%,#fff9f1 100%);} h1,h2,h3 {color:#17324d;font-weight:900!important;} [data-testid="stSidebar"] {background:linear-gradient(180deg,#e4f7ff,#f1edff);} .hero {position:relative;overflow:hidden;padding:35px;border-radius:25px;color:white; background:linear-gradient(120deg,#22577a,#38a3a5,#80cfa9); box-shadow:0 12px 30px #22577a22;animation:fade .8s ease-out;} .hero h1,.hero h2,.hero p {color:white!important;} .hero h1 {font-size:clamp(2rem,5vw,3.5rem);} .hero-art {position:absolute;right:6%;top:12%;font-size:clamp(3rem,8vw,6rem); animation:bob 3s ease-in-out infinite;} @keyframes bob {0%,100%{transform:translateY(0) rotate(-4deg)}50%{transform:translateY(-13px) rotate(4deg)}} @keyframes fade {from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}} .bubble {display:inline-block;padding:8px 13px;margin:4px;border-radius:22px; background:#ffffff33;color:white;font-weight:900;} .feature {background:white;border:1px solid #e4edf4;border-radius:18px; padding:18px;min-height:145px;box-shadow:0 5px 16px #1e415a0c;} .feature .emoji {font-size:2rem;} .feature h3 {font-size:1.1rem;margin:5px 0;} .feature p {color:#536779;font-size:.94rem;} .banner {background:#e9f7f5;border-left:5px solid #38a3a5;padding:14px 18px;border-radius:14px;} .small-note {font-size:.9rem;color:#536779;} </style> """, unsafe_allow_html=True)

# Each tuple: question ID, source-derived question wording, synthetic demo response.
# Questions follow the KID-METABO Research Development Document, Part II, pp. 9–17.
DEMO_QUESTIONNAIRE = {
"A. Child and respondent details": [
("A1","Study identification code","DEMO-001"),
("A2","Date of questionnaire completion","03/12/2026"),
("A3","Recruitment setting","Demonstration / synthetic case"),
("A4","Region and settlement type","Almaty; urban"),
("A5","Child date of birth and age","Age: 10 years 0 months (date of birth omitted in demo)"),
("A6","Sex variable required for selected growth reference","Female (demo value; must be confirmed from the appropriate record in real research)"),
("A7","School grade / educational stage","Primary grades"),
("A8","Who is completing this form?","Mother"),
("A9","Language used for this interview","English; no interpreter used"),
("A10","Child participation","Child contributed to diet, activity, screen, sleep and wellbeing questions; caregiver supported responses"),
],
"B. Household and family history": [
("B1","Who usually lives with the child?","Both parents"),
("B2","How many children under 18 live in the household?","2"),
("B3","Has a biological parent or sibling ever been told by a health professional that they have obesity?","No"),
("B4","Has a biological parent or sibling been diagnosed with type 2 diabetes?","Not known"),
("B5","Has a biological parent or sibling been diagnosed with high blood pressure?","No"),
("B6","Has a biological parent or sibling been diagnosed with high cholesterol or another lipid disorder?","Not known"),
("B7","Has a close biological relative had cardiovascular disease at a relatively young age?","No known history"),
("B8","Was the child born preterm (before 37 completed weeks)?","No"),
("B9","Is the child’s birth weight known?","Yes; 3,200 g (fictional demo value)"),
("B10","Was gestational diabetes reported during the pregnancy?","Not known"),
],
"C. Health and medical history": [
("C1","Has a health professional diagnosed the child with a long-term medical condition?","No known long-term condition reported"),
("C2","Is the child currently taking prescribed medicines or supplements regularly?","No"),
("C3","Has the child used any medicine for more than 2 weeks that may affect appetite, weight or growth?","No"),
("C4","Has the child’s weight or growth changed noticeably more quickly than expected?","No noticeable change reported"),
("C5","Has a clinician previously discussed the child’s weight, growth or nutrition with the family?","No"),
("C6","Does the child often feel unusually thirsty or pass urine more often than usual?","No"),
("C7","Does the child snore loudly or have breathing pauses during sleep?","Never reported"),
("C8","Does a health condition, pain or disability make movement difficult for the child?","No"),
("C9","Does the child have any food allergy, intolerance or medically required diet?","No known allergy or prescribed diet"),
("C10","Is there anything else about the child’s health that the clinician should know?","No additional health concern reported in this fictional example"),
],
"D. Food and eating patterns": [
("D1","On how many of the past 7 days did the child eat breakfast?","5–6 days"),
("D2","On how many days did the child eat at least one meal with a parent, caregiver or other family member?","5–6 days"),
("D3","On a usual day, how many portions of fruit does the child eat?","1 portion"),
("D4","On a usual day, how many portions of vegetables does the child eat?","1 portion"),
("D5","On how many of the past 7 days did the child drink sugar-sweetened beverages?","1–2 days"),
("D6","On a day when the child drinks a sugar-sweetened beverage, how many servings are usually consumed?","1 serving; approximate volume not recorded"),
("D7","How often does the child drink plain water during the day?","3–4 times"),
("D8","On how many days did the child eat sweets, chocolate, biscuits, cakes or other sweet snacks?","3–4 days; usually 1 occasion"),
("D9","On how many days did the child eat packaged salty snacks (for example crisps or similar snacks)?","1–2 days; usually 1 occasion"),
("D10","How often did the child eat food from a fast-food outlet or takeaway?","1 time in the past 7 days"),
("D11","How often did the child eat processed meat (for example sausages, hot dogs or similar products)?","1–2 days"),
("D12","How often did the child eat while watching television, using a phone/tablet or playing a video game?","1–2 days"),
("D13","How often did the child eat a meal or snack within the hour before going to sleep?","1–2 nights"),
("D14","Does the child usually stop eating when comfortably full?","Usually"),
("D15","Has the child intentionally skipped meals to change their body shape or weight?","No (fictional demo response; sensitive item must be administered privately and appropriately)"),
("D16","Are there days when the household does not have enough money or resources to obtain the foods it would like for the child?","Never"),
("D17","How often is fruit available at home for the child?","Most days"),
("D18","How often are vegetables available at home for the child?","Every day"),
("D19","Who usually decides what food is purchased or prepared for the child?","Parent/caregiver"),
("D20","Are there cultural, religious, allergy-related, economic or personal reasons that influence food choices?","No specific restriction reported"),
],
"E. Physical activity and movement": [
("E1","On how many of the past 7 days was the child physically active for a total of at least 60 minutes?","3 days"),
("E2","On a usual day, approximately how much time does the child spend in moderate-to-vigorous activity?","30–59 minutes"),
("E3","On how many days did the child do vigorous activity that makes them breathe much faster or sweat?","2 days"),
("E4","Does the child take part in organized sport, dance, swimming or another structured activity?","Yes; swimming; 1 session per week; about 45 minutes"),
("E5","On how many days does the child have active play or informal movement outside organized sport?","3–4 days"),
("E6","How does the child usually travel to school or regular activities?","Car / mixed"),
("E7","How many physical education lessons does the child usually have at school each week?","2"),
("E8","What makes it difficult for the child to be physically active?","Limited time on some school days"),
("E9","Does the child have the equipment, clothing, facilities or support needed for the activities they enjoy?","Usually"),
("E10","What type of movement would the child most enjoy doing more often?","Swimming, cycling and outdoor games"),
],
"F. Sedentary behaviour and screen use": [
("F1","On a usual school day, how much recreational screen time does the child have outside schoolwork?","1–2 hours"),
("F2","On a usual non-school day, how much recreational screen time does the child have?","2–3 hours"),
("F3","How often does the child use a screen during meals or snacks?","1–2 days"),
("F4","During long periods of sitting, how often does the child take a movement break?","About every hour"),
("F5","How much time does the child spend sitting for homework, reading, transport or other non-screen activities?","2–4 hours"),
("F6","Does the child usually use a phone, tablet, television or computer during the hour before sleep?","Some nights"),
],
"G. Sleep and rest": [
("G1","What time does the child usually go to bed on school nights?","21:30"),
("G2","What time does the child usually wake up on school days?","07:00"),
("G3","Approximately how many hours does the child sleep on a typical school night?","9–10 hours"),
("G4","Is the child’s bedtime and wake time similar from day to day?","Mostly regular"),
("G5","Does the child usually have difficulty falling asleep?","Never"),
("G6","Does the child have any of the following sleep-related symptoms?","Loud snoring: never; breathing pauses/gasping: no; unusual daytime sleepiness: never"),
],
"H. Wellbeing and social experience": [
("H1","Does the child feel comfortable taking part in physical activities with other children?","Usually"),
("H2","Has anyone teased, bullied or made hurtful comments to the child about their body, size, eating or activity?","No"),
("H3","Has the child avoided sport, swimming or other activities because they felt uncomfortable about their body or being watched?","No"),
("H4","When the child feels worried, bored or upset, do eating patterns sometimes change?","Sometimes"),
("H5","Does the child feel that the family can make one small health-related routine change together?","Yes; family discussion may help"),
("H6","What is the family’s main priority for the child’s health at this time?","Improve fitness and maintain regular sleep and meal routines"),
("H7","Has stress or a difficult situation affected the child’s eating, activity or sleep recently?","No"),
("H8","Has the child intentionally vomited, used laxatives or taken unprescribed products to change body shape or weight?","Not asked under protocol in this fictional caregiver-completed demo"),
],
"I. Home, school and access context": [
("I1","Is there a safe place near home where the child can play, walk or be active?","Yes"),
("I2","Does the family usually have access to affordable fruit and vegetables?","Usually"),
("I3","Does the child have opportunities for movement during the school day beyond formal physical education?","Sometimes"),
("I4","Which factors make healthy routines difficult for the family?","Time and school schedule"),
("I5","What kind of support would be most useful to the family?","Practical meal ideas and enjoyable activity options"),
("I6","What is one small change the child and family would be willing to try first?","Plan a family walk or active play on three evenings each week"),
("I7","Does the child usually eat meals or snacks provided by school or another childcare setting?","3–4 days; school canteen"),
("I8","Are nutritious food and drinking-water options readily available where the child spends the school day?","Sometimes"),
("I9","Has the family had difficulty accessing a healthcare appointment for the child when needed?","No"),
("I10","What is the family’s preferred way to receive follow-up or health information?","In-person visit or secure digital platform"),
],
}

TOTAL_RESPONSES = sum(len(items) for items in DEMO_QUESTIONNAIRE.values())
FLAT_ANSWERS = {
    qid: {"question": question, "answer": answer, "section": section}
    for section, items in DEMO_QUESTIONNAIRE.items()
    for qid, question, answer in items
}

# Demo profile: intentionally fictional and clearly labelled.
DEMO_REGISTRATION = {
    "Respondent": "Mother",
    "Case ID": "DEMO-001",
    "Child label": "Demo child — no real name",
    "Sex for growth-reference selection": "Female",
    "Age (years)": 10,
    "Region": "Almaty",
    "Settlement": "Urban",
}
DEMO_MEASUREMENTS = {
    "Age (years)": 10, "Sex for reference": "Female",
    "Height (cm)": 140.0, "Weight (kg)": 35.0,
    "BMI (kg/m²)": round(35.0 / (1.4 ** 2), 2),
    "Waist circumference (cm)": "Not entered",
    "Waist-to-height ratio": "Not calculated",
    "Systolic BP (mmHg)": "Not entered",
    "Diastolic BP (mmHg)": "Not entered",
    "Measurement date": "2026-12-03", "Entered by": "Demonstration data"
}

# Session state keys are deliberately separate from widget keys.
defaults = {
    "active_case": "DEMO-001",
    "registration_record": DEMO_REGISTRATION.copy(),
    "answers_record": FLAT_ANSWERS.copy(),
    "measurements_record": DEMO_MEASUREMENTS.copy(),
    "consent_record": {
        "Status": "Synthetic demonstration record — not real consent",
        "Date": "2026-12-03",
        "Note": "No real child or guardian participated in creating this demo record."
    },
    "doctor_review_record": {},
    "saved_reports_record": []
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value.copy() if isinstance(value, (dict, list)) else value

def case_data():
    return {
        "case_id": st.session_state.active_case,
        "registration": st.session_state.registration_record,
        "consent": st.session_state.consent_record,
        "questionnaire_total_prefilled_responses": TOTAL_RESPONSES,
        "questionnaire": st.session_state.answers_record,
        "measurements": st.session_state.measurements_record,
        "doctor_review": st.session_state.doctor_review_record,
    }

def report_text():
    data = case_data()
    return (
        "KID-METABO SMART — SYNTHETIC DEMONSTRATION CASE\n"
        + "=" * 64 + "\n"
        + f"Generated: {datetime.now():%Y-%m-%d %H:%M}\n"
        + f"Case: {data['case_id']}\n"
        + "DATA STATUS: All questionnaire answers are fictional, preloaded demonstration values.\n\n"
        + "REGISTRATION\n" + json.dumps(data["registration"], indent=2, ensure_ascii=False) + "\n\n"
        + "QUESTIONNAIRE RESPONSES\n" + json.dumps(data["questionnaire"], indent=2, ensure_ascii=False) + "\n\n"
        + "MEASUREMENTS\n" + json.dumps(data["measurements"], indent=2, ensure_ascii=False) + "\n\n"
        + "CLINICIAN REVIEW\n" + json.dumps(data["doctor_review"], indent=2, ensure_ascii=False) + "\n\n"
        + "LIMITATIONS\n"
        + "- Research-development prototype; not validated for clinical use.\n"
        + "- Questionnaire answers are synthetic and do not represent a real child.\n"
        + "- No validated questionnaire score or automatic diagnosis is generated.\n"
        + "- BMI-for-age z-score and pediatric BP interpretation are not implemented.\n"
        + "- A qualified clinician must independently assess any real child.\n"
    )


# ---------------- LOCAL DATABASE / PERSISTENCE ----------------
# SQLite saves records across Streamlit reruns and app process restarts while
# the deployed app filesystem remains available. Streamlit Community Cloud
# storage is not guaranteed across rebuilds/restarts: export backups regularly.
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kid_metabo_records.db")

def db_connect():
    conn = sqlite3.connect(DB_PATH, timeout=20, check_same_thread=False)
    conn.execute(""" CREATE TABLE IF NOT EXISTS cases ( case_id TEXT PRIMARY KEY, payload TEXT NOT NULL, updated_at TEXT NOT NULL ) """)
    conn.commit()
    return conn

def save_case_to_db():
    payload = json.dumps(case_data(), ensure_ascii=False, default=str)
    with db_connect() as conn:
        conn.execute(
            "INSERT INTO cases(case_id,payload,updated_at) VALUES(?,?,?) "
            "ON CONFLICT(case_id) DO UPDATE SET payload=excluded.payload, updated_at=excluded.updated_at",
            (st.session_state.active_case, payload, datetime.now().isoformat(timespec="seconds"))
        )
        conn.commit()

def load_case_from_db(case_id):
    with db_connect() as conn:
        row = conn.execute("SELECT payload FROM cases WHERE case_id=?", (case_id,)).fetchone()
    return json.loads(row[0]) if row else None

def apply_case_payload(payload):
    st.session_state.active_case = payload.get("case_id", "DEMO-001")
    st.session_state.registration_record = payload.get("registration", DEMO_REGISTRATION.copy())
    st.session_state.consent_record = payload.get("consent", st.session_state.consent_record)
    st.session_state.answers_record = payload.get("questionnaire", FLAT_ANSWERS.copy())
    st.session_state.measurements_record = payload.get("measurements", DEMO_MEASUREMENTS.copy())
    st.session_state.doctor_review_record = payload.get("doctor_review", {})

# Load a previously saved demo record if one exists; otherwise save the
# synthetic starter case immediately so it is already present in SQLite.
if "database_loaded" not in st.session_state:
    saved = load_case_from_db(st.session_state.active_case)
    if saved:
        apply_case_payload(saved)
    else:
        save_case_to_db()
    st.session_state.database_loaded = True

# ---------------- NAVIGATION ----------------
st.sidebar.markdown("## 👶🏻 KID-METABO SMART")
st.sidebar.caption("Pediatric metabolic-health research framework")
page = st.sidebar.radio("Explore the platform", [
    "🏡 Home", "🧭 10-Step Algorithm", "👨‍👩‍👧 Parent Portal",
    "🩺 Doctor Portal", "📝 Questionnaire", "📊 Calculations & Results",
    "🤖 AI Assistant", "📚 About the Research"
])
st.sidebar.divider()
st.sidebar.caption("Synthetic public demonstration only.")
st.sidebar.write(f"Case: **{st.session_state.active_case}**")
st.sidebar.metric("Prefilled answers", f"{TOTAL_RESPONSES}")

# ---------------- HOME ----------------
if page == "🏡 Home":
    st.markdown(""" <div class="hero"> <div class="hero-art">👶🏻🌱</div> <span class="bubble">GROW</span><span class="bubble">MOVE</span><span class="bubble">THRIVE</span> <h1>KID-METABO SMART</h1> <h2 style="font-size:1.35rem">Small steps. Stronger futures.</h2> <p>An AI-assisted digital framework for pediatric metabolic-risk screening and personalized family guidance in Kazakhstan.</p> </div>""", unsafe_allow_html=True)
    st.write("")
    st.markdown("### Welcome to a healthier-growth journey 👶🏻")
    st.write("This demonstration opens with a fictional case and a fully preloaded questionnaire. Explore the workflow, structured answers, transparent calculations and AI explanation interface.")
    cols = st.columns(4)
    for col, emoji, title, desc in zip(cols,
        ["🧩","📏","💡","🤝"],
        ["Understand","Measure","Explain","Connect"],
        ["Explore family and lifestyle context.",
         "Review recorded anthropometry transparently.",
         "Explain structured information clearly.",
         "Support family-clinician communication."]):
        with col:
            st.markdown(f"<div class='feature'><div class='emoji'>{emoji}</div><h3>{title}</h3><p>{desc}</p></div>", unsafe_allow_html=True)
    st.success(f"Demo case {st.session_state.active_case} is loaded with {TOTAL_RESPONSES} fictional questionnaire responses.")
    st.info("Records are saved in the app's local SQLite database. Download a backup regularly; Streamlit Cloud may reset local files during rebuilds or restarts.")
    st.info("Open **Questionnaire** to see all prefilled responses, or **AI Assistant** to ask Gemini to explain this case.")

# ---------------- ALGORITHM ----------------
elif page == "🧭 10-Step Algorithm":
    st.title("🧭 Proposed 10-Step KID-METABO Algorithm")
    steps = [
        ("1. Define setting and eligibility","Specify target age, setting, trained staff, protocol and referral access."),
        ("2. Obtain permission and assent","Parent/guardian consent and age-appropriate child assent; protect privacy and withdrawal rights."),
        ("3. Complete questionnaire","Parent/caregiver report with child input where appropriate; retain missing/unknown responses distinctly."),
        ("4. Measure growth and clinical indicators","Standardized height and weight; BMI-for-age reference; BP and waist only under a prespecified protocol."),
        ("5. Clinician reviews the child","Review growth trajectory, symptoms, history, medicines, psychosocial factors and examination."),
        ("6. Check clinical override","Concerning symptoms or clinician concern bypass routine questionnaire categorization."),
        ("7. Select care pathway","Prevention, overweight support, obesity care, specialist referral or alternative growth concern pathway."),
        ("8. Agree family-centred plan","Feasible nutrition, activity and sleep goals; avoid shame, punitive restriction and unsupervised dieting."),
        ("9. Follow up and adapt","Review engagement, behaviours, growth trajectory, wellbeing and clinical findings."),
        ("10. Evaluate the research tool","Assess acceptability, feasibility, missingness, reliability, validity and later outcomes.")
    ]
    for title, desc in steps:
        with st.expander(title, expanded=False):
            st.write(desc)
    st.warning("Questionnaire = context, not diagnosis. Anthropometry = growth/weight-status screening, not a complete metabolic diagnosis. Clinician assessment takes priority.")

# ---------------- PARENT PORTAL ----------------
elif page == "👨‍👩‍👧 Parent Portal":
    st.title("👨‍👩‍👧 Parent / Caregiver Portal")
    st.markdown("<div class='banner'>A fictional demonstration case is preloaded. You can review or edit its non-identifying demo details.</div>", unsafe_allow_html=True)
    current = st.session_state.registration_record
    with st.form("registration_edit_form"):
        st.subheader("Case registration")
        c1, c2 = st.columns(2)
        with c1:
            case_id_input = st.text_input("Case ID", value=str(current.get("Case ID", "DEMO-001")))
            respondent_input = st.selectbox("Respondent", ["Mother","Father","Grandparent","Other caregiver","Child and caregiver together"],
                index=["Mother","Father","Grandparent","Other caregiver","Child and caregiver together"].index(current.get("Respondent","Mother"))
                if current.get("Respondent","Mother") in ["Mother","Father","Grandparent","Other caregiver","Child and caregiver together"] else 0)
            age_input = st.number_input("Child age (years)", min_value=5, max_value=17, value=int(current.get("Age (years)",10)), step=1)
            label_input = st.text_input("Child initials / demo label (not full name)", value=str(current.get("Child label","Demo child — no real name")))
        with c2:
            sex_options = ["Female","Male","Not recorded / needs review"]
            sex_current = current.get("Sex for growth-reference selection","Female")
            sex_input = st.selectbox("Sex variable for growth-reference selection", sex_options,
                index=sex_options.index(sex_current) if sex_current in sex_options else 2)
            region_input = st.selectbox("Region", ["Almaty","Astana","Shymkent","Other"], index=["Almaty","Astana","Shymkent","Other"].index(current.get("Region","Almaty")) if current.get("Region","Almaty") in ["Almaty","Astana","Shymkent","Other"] else 3)
            settlement_input = st.selectbox("Settlement", ["Urban","Rural","Other / not recorded"],
                index=["Urban","Rural","Other / not recorded"].index(current.get("Settlement","Urban")) if current.get("Settlement","Urban") in ["Urban","Rural","Other / not recorded"] else 2)
        save_registration = st.form_submit_button("Save registration", use_container_width=True)
    if save_registration:
        if not case_id_input.strip():
            st.error("Please enter a case ID.")
        else:
            st.session_state.active_case = case_id_input.strip()
            st.session_state.registration_record = {
                "Respondent": respondent_input, "Case ID": case_id_input.strip(),
                "Child label": label_input.strip() or "Demo child",
                "Sex for growth-reference selection": sex_input,
                "Age (years)": int(age_input), "Region": region_input, "Settlement": settlement_input
            }
            # Keep measurement age/sex synchronized with the registration record.
            st.session_state.measurements_record["Age (years)"] = int(age_input)
            st.session_state.measurements_record["Sex for reference"] = sex_input
            save_case_to_db()
            st.success("Registration saved to the local case database.")
            st.rerun()
    st.subheader("Demonstration acknowledgement")
    st.json(st.session_state.consent_record)
    st.success(f"{len(st.session_state.answers_record)} questionnaire answers are linked to case {st.session_state.active_case}.")
    st.caption("All preloaded answers are synthetic. No real participant data or consent is represented.")

# ---------------- DOCTOR PORTAL ----------------
elif page == "🩺 Doctor Portal":
    st.title("🩺 Doctor / Healthcare Professional Portal")
    st.markdown("<div class='banner'>Demonstration workspace. Measurements and reviews are fictional and must not be used for clinical decisions.</div>", unsafe_allow_html=True)
    st.subheader(f"Case: {st.session_state.active_case}")
    st.write(f"Prefilled questionnaire responses: **{len(st.session_state.answers_record)}**")
    m = st.session_state.measurements_record
    with st.form("measurement_entry_form"):
        st.subheader("Anthropometry and clinical measurements")
        a, b = st.columns(2)
        with a:
            age_m = st.number_input("Age (years)", min_value=5.0, max_value=17.99, value=float(m.get("Age (years)",10)), step=0.1, key="measure_age_input")
            sex_m = st.selectbox("Sex for growth reference", ["Female","Male","Not recorded / needs review"],
                index=["Female","Male","Not recorded / needs review"].index(m.get("Sex for reference","Female")) if m.get("Sex for reference","Female") in ["Female","Male","Not recorded / needs review"] else 2,
                key="measure_sex_input")
            height_m = st.number_input("Height (cm)", min_value=50.0, max_value=220.0, value=float(m.get("Height (cm)",140.0)), step=0.1, key="measure_height_input")
            weight_m = st.number_input("Weight (kg)", min_value=5.0, max_value=200.0, value=float(m.get("Weight (kg)",35.0)), step=0.1, key="measure_weight_input")
            waist_default = float(m.get("Waist circumference (cm)", 0) or 0) if str(m.get("Waist circumference (cm)", "0")).replace(".","",1).isdigit() else 0.0
            waist_m = st.number_input("Waist circumference (cm, optional; enter 0 if not measured)", min_value=0.0, max_value=200.0, value=waist_default, step=0.1, key="measure_waist_input")
        with b:
            sbp_m = st.number_input("Systolic BP (mmHg, optional; 0 if not measured)", min_value=0, max_value=250, value=int(m.get("Systolic BP (mmHg)",0)) if str(m.get("Systolic BP (mmHg)","0")).isdigit() else 0, step=1, key="measure_sbp_input")
            dbp_m = st.number_input("Diastolic BP (mmHg, optional; 0 if not measured)", min_value=0, max_value=160, value=int(m.get("Diastolic BP (mmHg)",0)) if str(m.get("Diastolic BP (mmHg)","0")).isdigit() else 0, step=1, key="measure_dbp_input")
            measure_date = st.date_input("Measurement date", value=date.today(), key="measure_date_input")
            entered_by = st.selectbox("Measurements entered by", ["Healthcare professional","Research staff","Demonstration data"], key="measure_by_input")
        save_measurements = st.form_submit_button("Calculate and save measurements", use_container_width=True)
    if save_measurements:
        if height_m <= 0 or weight_m <= 0:
            st.error("Height and weight must be greater than zero.")
        else:
            bmi_value = weight_m / ((height_m / 100.0) ** 2)
            whtr_value = (waist_m / height_m) if waist_m > 0 else None
            st.session_state.measurements_record = {
                "Age (years)": round(float(age_m), 2), "Sex for reference": sex_m,
                "Height (cm)": round(float(height_m), 1), "Weight (kg)": round(float(weight_m), 1),
                "BMI (kg/m²)": round(bmi_value, 2),
                "Waist circumference (cm)": round(waist_m,1) if waist_m > 0 else "Not measured",
                "Waist-to-height ratio": round(whtr_value,3) if whtr_value is not None else "Not calculated",
                "Systolic BP (mmHg)": int(sbp_m) if sbp_m > 0 else "Not measured",
                "Diastolic BP (mmHg)": int(dbp_m) if dbp_m > 0 else "Not measured",
                "Measurement date": str(measure_date), "Entered by": entered_by
            }
            save_case_to_db()
            st.success("Measurements calculated and saved to the local case database.")
            st.rerun()
    st.subheader("Current saved measurement summary")
    m = st.session_state.measurements_record
    x, y, z = st.columns(3)
    x.metric("BMI", f"{m.get('BMI (kg/m²)', 0):.2f} kg/m²")
    y.metric("Height", f"{m.get('Height (cm)', 0):.1f} cm")
    z.metric("Weight", f"{m.get('Weight (kg)', 0):.1f} kg")
    st.json(m)
    st.warning("BMI in children must be interpreted using age- and sex-specific BMI-for-age references. This app does not calculate WHO z-scores or classify weight status. BP values are stored only; pediatric interpretation requires a validated clinical protocol.")
    st.divider()
    st.subheader("Clinician review (optional demo entry)")
    with st.form("doctor_review_form"):
        clinician = st.text_input("Clinician name / identifier (demo)", key="review_clinician")
        role = st.selectbox("Professional role", ["Pediatrician","Family physician","Nurse","Research reviewer","Other"], key="review_role")
        review_status = st.selectbox("Review status", [
            "Not yet reviewed", "Reviewed — no immediate concern documented",
            "Further clinical assessment considered appropriate", "Urgent assessment advised"
        ], key="review_status")
        notes = st.text_area("Independent clinical notes", key="review_notes")
        plan = st.text_area("Clinician-directed investigations / follow-up", key="review_plan")
        review_date = st.date_input("Review date", value=date.today(), key="review_date")
        submitted = st.form_submit_button("Save demo clinician review", use_container_width=True)
    if submitted:
        st.session_state.doctor_review_record = {
            "Clinician": clinician, "Role": role, "Review status": review_status,
            "Clinical notes": notes, "Clinician-directed follow-up": plan,
            "Review date": str(review_date)
        }
        save_case_to_db()
        st.success("Clinician review saved to the local case database.")

# ---------------- QUESTIONNAIRE ----------------
elif page == "📝 Questionnaire":
    st.title("📝 KID-METABO Parent-Assisted Questionnaire")
    st.markdown(f"**Case:** `{st.session_state.active_case}` · **Prefilled responses:** `{TOTAL_RESPONSES}`")
    st.info("Every answer below is a fictional synthetic value embedded in this app's code. These are not real participant data and do not constitute validated questionnaire scoring.")
    for section, items in DEMO_QUESTIONNAIRE.items():
        with st.expander(f"{section} — {len(items)} prefilled answers", expanded=False):
            for qid, question, answer in items:
                st.markdown(f"**{qid}. {question}**")
                st.write(answer)
                st.divider()
    st.subheader("Structured response record")
    st.download_button(
        "⬇️ Download all prefilled questionnaire answers (JSON)",
        data=json.dumps(st.session_state.answers_record, ensure_ascii=False, indent=2),
        file_name="KID_METABO_DEMO_001_questionnaire.json",
        mime="application/json",
        use_container_width=True
    )
    st.caption("The 90 items follow the proposed Part II questionnaire structure (sections A–I) in the KID-METABO Research Development Document, Version 1.0, 22 November 2026.")

# ---------------- CALCULATIONS ----------------
elif page == "📊 Calculations & Results":
    st.title("📊 Anthropometry, Calculations & Results")
    m = st.session_state.measurements_record
    a, b, c = st.columns(3)
    a.metric("BMI (calculated)", f"{m['BMI (kg/m²)']:.2f} kg/m²")
    b.metric("Height", f"{m['Height (cm)']:.1f} cm")
    c.metric("Weight", f"{m['Weight (kg)']:.1f} kg")
    st.latex(r"\mathrm{BMI}=\frac{\mathrm{Weight\ (kg)}}{\mathrm{Height\ (m)}^2}")
    st.write("**Recorded inputs**")
    st.json(m)
    st.warning("For children, BMI must be interpreted using age- and sex-specific pediatric growth references. This prototype does not calculate WHO BMI-for-age z-scores or assign weight categories. Do not apply adult BMI cut-offs.")
    st.markdown("### Data completeness")
    st.write(f"Questionnaire answers available: {TOTAL_RESPONSES}/{TOTAL_RESPONSES}")
    st.write("Waist circumference: not entered in this synthetic case.")
    st.write("Blood pressure: not entered; no BP interpretation is possible.")
    st.write("Clinician review: " + ("recorded" if st.session_state.doctor_review_record else "not yet recorded"))
    report = report_text()
    st.download_button("⬇️ Download complete demo case report", data=report,
        file_name="KID_METABO_DEMO_001_report.txt", mime="text/plain", use_container_width=True)
    if st.button("Save current case to database", use_container_width=True):
        save_case_to_db()
        st.success("Current case saved.")
    st.download_button("⬇️ Download a full backup (JSON)", data=json.dumps(case_data(), ensure_ascii=False, indent=2),
        file_name=f"{st.session_state.active_case}_backup.json", mime="application/json", use_container_width=True)
    uploaded_backup = st.file_uploader("Restore a previous case backup (JSON)", type=["json"], key="restore_case_json")
    if uploaded_backup is not None and st.button("Restore uploaded backup", key="restore_backup_button"):
        try:
            restored = json.loads(uploaded_backup.getvalue().decode("utf-8"))
            if not isinstance(restored, dict) or "case_id" not in restored:
                raise ValueError("The file does not look like a KID-METABO case backup.")
            apply_case_payload(restored)
            save_case_to_db()
            st.success("Backup restored and saved.")
            st.rerun()
        except Exception as e:
            st.error(f"Could not restore backup: {e}")
    st.download_button("⬇️ Download structured case data for AI/testing (JSON)",
        data=json.dumps(case_data(), ensure_ascii=False, indent=2),
        file_name="KID_METABO_DEMO_001_case.json", mime="application/json", use_container_width=True)

"- Consider family, school and social circumstances.",
            "",
            "LIMITATIONS",
            "This is an automatically assembled factual summary, "
            "not an AI-generated clinical assessment.",
            "It does not diagnose, classify risk or prescribe treatment.",
            "A qualified clinician must independently assess any real child."
        ])

        return "\n".join(lines)

    def ask_gemini(prompt):
        from google import genai

        api_key = st.secrets.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("Gemini API key is missing.")

        model = st.secrets.get(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=model,
            contents=prompt
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return response.text

    def ask_groq(prompt):
        from groq import Groq

        api_key = st.secrets.get("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("Groq API key is missing.")

        model = st.secrets.get(
            "GROQ_MODEL",
            "llama-3.3-70b-versatile"
        )

        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a safe educational assistant. "
                        "Follow every clinical safety restriction "
                        "in the user's prompt."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,
            max_tokens=1800
        )

        result = response.choices[0].message.content

        if not result:
            raise RuntimeError("Groq returned an empty response.")

        return result

    if st.button("Generate explanation", use_container_width=True):

        prompt = build_ai_prompt()

        answer = None
        provider = None
        errors = []

        # LAYER 1: GEMINI
        with st.spinner("Trying primary AI: Gemini..."):
            for attempt in range(2):
                try:
                    answer = ask_gemini(prompt)
                    provider = "Gemini"
                    break
                except Exception as exc:
                    errors.append(
                        f"Gemini attempt {attempt + 1}: {str(exc)}"
                    )
                    if attempt == 0:
                        time.sleep(1.5)

        # LAYER 2: GROQ
        if answer is None:
            with st.spinner("Gemini unavailable. Switching to Groq..."):
                try:
                    answer = ask_groq(prompt)
                    provider = "Groq backup"
                except Exception as exc:
                    errors.append(f"Groq: {str(exc)}")

        # LAYER 3: LOCAL FALLBACK
        if answer is None:
            answer = local_clinical_summary()
            provider = "Local fallback"

        st.markdown("### Explanation")

        if provider == "Gemini":
            st.success("Response generated using Gemini.")
        elif provider == "Groq backup":
            st.info("Gemini was unavailable. Groq generated the response.")
        else:
            st.warning(
                "External AI services were unavailable. "
                "A local structured summary is displayed."
            )

        st.markdown(answer)

        st.caption(
            f"Response source: {provider} | "
            f"Generated: {datetime.now():%Y-%m-%d %H:%M}"
        )

        st.caption(
            "Educational support only. Not a diagnosis or treatment plan."
        )
        if errors:
            with st.expander("Technical connection details"):
                for error in errors:
                    st.write(error)
# ---------------- ABOUT ----------------
elif page == "📚 About the Research":
    st.title("📚 About the Research")
    st.header("Research title")
    st.write("**KID-METABO SMART: Development of an AI-Assisted Digital Framework for Pediatric Metabolic-Risk Screening and Personalized Family Guidance in Kazakhstan.**")
    st.header("Research aim")
    st.write("To develop a culturally adaptable digital framework integrating lifestyle questionnaire findings, standardized pediatric anthropometry and clinician-led assessment to support personalized family guidance and appropriate clinical referral.")
    st.header("Specific objectives")
    for item in [
        "Identify relevant lifestyle, family-history and environmental factors.",
        "Develop a structured parent-assisted questionnaire for children aged 5–17 years.",
        "Integrate transparent anthropometric calculations and appropriate pediatric reference standards in future development.",
        "Design a ten-stage workflow connecting family-reported information with clinician review.",
        "Explore AI-assisted explanation while preserving clinician oversight.",
        "Plan expert review, usability testing and future clinical validation."
    ]:
        st.markdown("- " + item)
    st.header("Methodology and instrument status")
    st.write("This prototype uses the proposed KID-METABO Research Development Document, Version 1.0, 22 November 2026. Its Part II questionnaire contains sections A–I and 90 items in this implementation. The instrument remains a draft for expert review, cognitive interviewing, cultural adaptation and pilot testing; it has not been validated or approved for routine clinical use.")
    st.header("Ethics, privacy and limitations")
    st.write("This is a **research-stage educational prototype**, not a validated diagnostic tool or medical device. The demonstration record and all 90 answers are synthetic. No real child participated in creating this demo record. Real research involving children requires institutional ethics approval, parent/guardian consent, age-appropriate child assent, secure data management and an approved referral pathway. The questionnaire does not produce a validated risk score. BMI-for-age z-score and validated pediatric blood-pressure interpretation are not implemented.")
    st.header("Future development")
    st.write("Future work may include expert-panel review, cognitive interviews, Kazakh/Russian cultural adaptation, usability testing, secure database architecture, validated pediatric growth references, privacy/security assessment and prospective validation following ethics approval.")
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
st.caption("KID-METABO SMART • Synthetic research demonstration • Case DEMO-001")
