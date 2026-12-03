import streamlit as st

import pandas as pd

import sqlite3

import json

import os

import io

import time

from datetime import date, datetime

 

# ============================================================

# KID-METABO SMART

# Pediatric metabolic-health research prototype

# ============================================================

 

st.set_page_config(

   page_title="KID-METABO SMART",

   page_icon="👶🏻",

   layout="wide",

   initial_sidebar_state="expanded"

)

 

DB_PATH = os.path.join(

   os.path.dirname(os.path.abspath(__file__)),

   "kid_metabo_records.db"

)

 

# ---------------- DESIGN ----------------

 

st.markdown("""

<style>

@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap');

 

html, body, [class*="css"] {

   font-family: Nunito, sans-serif;

}

 

.stApp {

   background: linear-gradient(180deg,#f4fbff 0%,#fff9f1 100%);

}

 

h1,h2,h3 {

   color: #17324d;

   font-weight: 900 !important;

}

 

[data-testid="stSidebar"] {

   background: linear-gradient(180deg,#e4f7ff,#f1edff);

}

 

.hero {

   padding: 35px;

   border-radius: 25px;

   color: white;

   background: linear-gradient(120deg,#22577a,#38a3a5,#80cfa9);

   box-shadow: 0 12px 30px #22577a22;

}

 

.hero h1,.hero h2,.hero p {

   color: white !important;

}

 

.hero h1 {

   font-size: clamp(2rem,5vw,3.5rem);

}

 

.feature {

   background: white;

   border: 1px solid #e4edf4;

   border-radius: 18px;

   padding: 18px;

   min-height: 145px;

   box-shadow: 0 5px 16px #1e415a0c;

}

 

.feature h3 {

   font-size: 1.1rem;

}

 

.banner {

   background: #e9f7f5;

   border-left: 5px solid #38a3a5;

   padding: 14px 18px;

   border-radius: 14px;

}

 

.small-note {

   font-size: .9rem;

   color: #536779;

}

 

div[data-testid="stMetric"] {

   background: white;

   padding: 14px;

   border-radius: 14px;

   border: 1px solid #e4edf4;

}

</style>

""", unsafe_allow_html=True)

 

 

# ============================================================

# 1. QUESTIONNAIRE BANK

# Existing 90-item questionnaire: original question wording.

# Answers are initially blank. No fictional participant data.

# ============================================================

 

FULL_QUESTIONNAIRE = {

 

"A. Child and respondent details": [

("A1","Study identification code"),

("A2","Date of questionnaire completion"),

("A3","Recruitment setting"),

("A4","Region and settlement type"),

("A5","Child date of birth and age"),

("A6","Sex variable required for selected growth reference"),

("A7","School grade / educational stage"),

("A8","Who is completing this form?"),

("A9","Language used for this interview"),

("A10","Child participation")

],

 

"B. Household and family history": [

("B1","Who usually lives with the child?"),

("B2","How many children under 18 live in the household?"),

("B3","Has a biological parent or sibling ever been told by a health professional that they have obesity?"),

("B4","Has a biological parent or sibling been diagnosed with type 2 diabetes?"),

("B5","Has a biological parent or sibling been diagnosed with high blood pressure?"),

("B6","Has a biological parent or sibling been diagnosed with high cholesterol or another lipid disorder?"),

("B7","Has a close biological relative had cardiovascular disease at a relatively young age?"),

("B8","Was the child born preterm (before 37 completed weeks)?"),

("B9","Is the child’s birth weight known?"),

("B10","Was gestational diabetes reported during the pregnancy?")

],

 

"C. Health and medical history": [

("C1","Has a health professional diagnosed the child with a long-term medical condition?"),

("C2","Is the child currently taking prescribed medicines or supplements regularly?"),

("C3","Has the child used any medicine for more than 2 weeks that may affect appetite, weight or growth?"),

("C4","Has the child’s weight or growth changed noticeably more quickly than expected?"),

("C5","Has a clinician previously discussed the child’s weight, growth or nutrition with the family?"),

("C6","Does the child often feel unusually thirsty or pass urine more often than usual?"),

("C7","Does the child snore loudly or have breathing pauses during sleep?"),

("C8","Does a health condition, pain or disability make movement difficult for the child?"),

("C9","Does the child have any food allergy, intolerance or medically required diet?"),

("C10","Is there anything else about the child’s health that the clinician should know?")

],

 

"D. Food and eating patterns": [

("D1","On how many of the past 7 days did the child eat breakfast?"),

("D2","On how many days did the child eat at least one meal with a parent, caregiver or other family member?"),

("D3","On a usual day, how many portions of fruit does the child eat?"),

("D4","On a usual day, how many portions of vegetables does the child eat?"),

("D5","On how many of the past 7 days did the child drink sugar-sweetened beverages?"),

("D6","On a day when the child drinks a sugar-sweetened beverage, how many servings are usually consumed?"),

("D7","How often does the child drink plain water during the day?"),

("D8","On how many days did the child eat sweets, chocolate, biscuits, cakes or other sweet snacks?"),

("D9","On how many days did the child eat packaged salty snacks (for example crisps or similar snacks)?"),

("D10","How often did the child eat food from a fast-food outlet or takeaway?"),

("D11","How often did the child eat processed meat (for example sausages, hot dogs or similar products)?"),

("D12","How often did the child eat while watching television, using a phone/tablet or playing a video game?"),

("D13","How often did the child eat a meal or snack within the hour before going to sleep?"),

("D14","Does the child usually stop eating when comfortably full?"),

("D15","Has the child intentionally skipped meals to change their body shape or weight?"),

("D16","Are there days when the household does not have enough money or resources to obtain the foods it would like for the child?"),

("D17","How often is fruit available at home for the child?"),

("D18","How often are vegetables available at home for the child?"),

("D19","Who usually decides what food is purchased or prepared for the child?"),

("D20","Are there cultural, religious, allergy-related, economic or personal reasons that influence food choices?")

],

 

"E. Physical activity and movement": [

("E1","On how many of the past 7 days was the child physically active for a total of at least 60 minutes?"),

("E2","On a usual day, approximately how much time does the child spend in moderate-to-vigorous activity?"),

("E3","On how many days did the child do vigorous activity that makes them breathe much faster or sweat?"),

("E4","Does the child take part in organized sport, dance, swimming or another structured activity?"),

("E5","On how many days does the child have active play or informal movement outside organized sport?"),

("E6","How does the child usually travel to school or regular activities?"),

("E7","How many physical education lessons does the child usually have at school each week?"),

("E8","What makes it difficult for the child to be physically active?"),

("E9","Does the child have the equipment, clothing, facilities or support needed for the activities they enjoy?"),

("E10","What type of movement would the child most enjoy doing more often?")

],

 

"F. Sedentary behaviour and screen use": [

("F1","On a usual school day, how much recreational screen time does the child have outside schoolwork?"),

("F2","On a usual non-school day, how much recreational screen time does the child have?"),

("F3","How often does the child use a screen during meals or snacks?"),

("F4","During long periods of sitting, how often does the child take a movement break?"),

("F5","How much time does the child spend sitting for homework, reading, transport or other non-screen activities?"),

("F6","Does the child usually use a phone, tablet, television or computer during the hour before sleep?")

],

 

"G. Sleep and rest": [

("G1","What time does the child usually go to bed on school nights?"),

("G2","What time does the child usually wake up on school days?"),

("G3","Approximately how many hours does the child sleep on a typical school night?"),

("G4","Is the child’s bedtime and wake time similar from day to day?"),

("G5","Does the child usually have difficulty falling asleep?"),

("G6","Does the child have any of the following sleep-related symptoms?")

],

 

"H. Wellbeing and social experience": [

("H1","Does the child feel comfortable taking part in physical activities with other children?"),

("H2","Has anyone teased, bullied or made hurtful comments to the child about their body, size, eating or activity?"),

("H3","Has the child avoided sport, swimming or other activities because they felt uncomfortable about their body or being watched?"),

("H4","When the child feels worried, bored or upset, do eating patterns sometimes change?"),

("H5","Does the child feel that the family can make one small health-related routine change together?"),

("H6","What is the family’s main priority for the child’s health at this time?"),

("H7","Has stress or a difficult situation affected the child’s eating, activity or sleep recently?"),

("H8","Has the child intentionally vomited, used laxatives or taken unprescribed products to change body shape or weight?")

],

 

"I. Home, school and access context": [

("I1","Is there a safe place near home where the child can play, walk or be active?"),

("I2","Does the family usually have access to affordable fruit and vegetables?"),

("I3","Does the child have opportunities for movement during the school day beyond formal physical education?"),

("I4","Which factors make healthy routines difficult for the family?"),

("I5","What kind of support would be most useful to the family?"),

("I6","What is one small change the child and family would be willing to try first?"),

("I7","Does the child usually eat meals or snacks provided by school or another childcare setting?"),

("I8","Are nutritious food and drinking-water options readily available where the child spends the school day?"),

("I9","Has the family had difficulty accessing a healthcare appointment for the child when needed?"),

("I10","What is the family’s preferred way to receive follow-up or health information?")

]

}

 

 

# ============================================================

# 2. ADDITIONAL PDF-DERIVED ITEM BANK

# These are mapped to the closest existing full questionnaire

# items where possible. They are not represented as validated.

# ============================================================

 

PDF_QUESTIONNAIRE = {

"A. Core child information": [

("PDF_A1","Child date of birth","A5"),

("PDF_A2","Sex recorded for growth-reference selection","A6"),

("PDF_A3","Preferred interview language","A9")

],

"B. Family and early-life context": [

("PDF_B1","Family history of type 2 diabetes","B4"),

("PDF_B2","Family history of hypertension","B5"),

("PDF_B3","Family history of dyslipidemia","B6"),

("PDF_B4","Family history of obesity","B3"),

("PDF_B5","Prematurity or low birth weight","B8 / B9")

],

"C. Lifestyle and nutrition": [

("PDF_C1","Breakfast frequency","D1"),

("PDF_C2","Sugar-sweetened beverage frequency","D5"),

("PDF_C3","Fruit consumption","D3"),

("PDF_C4","Vegetable consumption","D4"),

("PDF_C5","Eating while using a screen","D12"),

("PDF_C6","Family meal frequency","D2"),

("PDF_C7","Household food insecurity","D16")

],

"D. Activity": [

("PDF_D1","Days with at least 60 minutes of activity","E1"),

("PDF_D2","Preferred physical activity","E10"),

("PDF_D3","Barriers to physical activity","E8")

],

"E. Screen time": [

("PDF_E1","School-day recreational screen time","F1"),

("PDF_E2","Non-school-day recreational screen time","F2")

],

"F. Sleep": [

("PDF_F1","Usual bedtime","G1"),

("PDF_F2","Usual sleep duration","G3"),

("PDF_F3","Snoring or sleep-related breathing concerns","G6")

],

"G. Health indicators": [

("PDF_G1","Rapid or unexplained weight change","C4"),

("PDF_G2","Excessive thirst or frequent urination","C6"),

("PDF_G3","Regular medication use","C2")

],

"H. Psychosocial support": [

("PDF_H1","Teasing or bullying related to body size","H2"),

("PDF_H2","Preferred family support","I5")

],

"I. Environment and barriers": [

("PDF_I1","Safe and affordable place for activity","I1"),

("PDF_I2","Main barrier to family health changes","I4")

]

}

 

 

# ============================================================

# 3. CLINICAL CARE LINKAGE

# These are prompts for review, not diagnoses or automatic

# clinical decisions.

# ============================================================

 

CLINICAL_LINKAGE = {

"C4": (

   "Reported change in weight or growth",

   "A rapid or unexpected change may require review of the growth trajectory, history and context.",

   "Confirm serial measurements and discuss relevant symptoms with a qualified clinician.",

   "Pediatrician / family physician"

),

"C6": (

   "Thirst or increased urination",

   "These symptoms can have several causes and warrant clinical assessment, particularly if persistent or accompanied by illness.",

   "Prompt clinician assessment. Urgent assessment may be needed if the child is acutely unwell.",

   "Pediatrician / family physician"

),

"C2": (

   "Regular medication or supplement use",

   "Some medicines may affect appetite, weight, sleep or growth.",

   "Review medication name, dose, duration and indication with the treating clinician.",

   "Prescribing clinician / pharmacist"

),

"C3": (

   "Medication potentially affecting growth or appetite",

   "Medication history can be relevant to growth and metabolic assessment.",

   "Document the medicine and discuss effects with the prescriber. Do not stop medication independently.",

   "Prescribing clinician"

),

"G6": (

   "Snoring or sleep-related breathing symptoms",

   "Persistent loud snoring, witnessed pauses or gasping may need sleep-related assessment.",

   "Clarify frequency, breathing pauses, daytime symptoms and consider clinician review.",

   "Pediatrician / sleep specialist"

),

"H2": (

   "Bullying or hurtful comments",

   "Bullying can affect psychological wellbeing, self-esteem and participation.",

   "Offer a private, supportive conversation and assess immediate safety and emotional wellbeing.",

   "Clinician / school wellbeing professional"

),

"D16": (

   "Household food access concern",

   "Food insecurity may affect nutrition, stress and the feasibility of family recommendations.",

   "Ask sensitively about support needs and available community or social services.",

   "Social worker / community health professional"

),

"E1": (

   "Physical activity pattern",

   "Reported activity helps describe movement opportunities and barriers.",

   "Explore enjoyable, safe and feasible activity options with the family.",

   "Family / physical activity professional"

),

"F1": (

   "School-day recreational screen time",

   "Screen time is one part of the child's daily routine and should be considered alongside sleep, activity and school demands.",

   "Discuss balanced routines and regular movement breaks without blame.",

   "Family / clinician"

),

"F2": (

   "Non-school-day recreational screen time",

   "Weekend and non-school-day routines may differ from school-day routines.",

   "Explore family-preferred routines and opportunities for movement and rest.",

   "Family / clinician"

),

"D3": (

   "Fruit intake",

   "Reported fruit intake provides context about dietary variety and access.",

   "Explore availability, preferences and practical family food choices.",

   "Dietitian / family"

),

"D4": (

   "Vegetable intake",

   "Reported vegetable intake provides context about dietary variety and access.",

   "Explore preferences, affordability and culturally appropriate options.",

   "Dietitian / family"

),

"I1": (

   "Safe place for activity",

   "Access to safe spaces can influence the family's ability to be active.",

   "Explore accessible indoor, outdoor, school or community options.",

   "Family / community health professional"

),

"I4": (

   "Barriers to family health changes",

   "Time, cost, access and family circumstances can affect feasibility.",

   "Agree on realistic support and one achievable family-selected change.",

   "Clinician / family"

),

"H8": (

   "Potential harmful weight-control behaviour",

   "This sensitive response may indicate a need for confidential assessment of eating behaviour and psychological wellbeing.",

   "Arrange a private, non-judgmental clinical assessment. Do not confront or shame the child.",

   "Pediatrician / mental health professional"

)

}

 

 

# ============================================================

# 4. DATABASE

# ============================================================

 

def db():

   conn = sqlite3.connect(DB_PATH, timeout=30)

   conn.execute("""

       CREATE TABLE IF NOT EXISTS cases (

           case_id TEXT PRIMARY KEY,

           payload TEXT NOT NULL,

           updated_at TEXT NOT NULL

       )

   """)

   conn.execute("""

       CREATE TABLE IF NOT EXISTS reviews (

           id INTEGER PRIMARY KEY AUTOINCREMENT,

           case_id TEXT NOT NULL,

           review_date TEXT,

           clinician TEXT,

           role TEXT,

           disposition TEXT,

           assessment TEXT,

           plan TEXT,

           followup_date TEXT,

           created_at TEXT

       )

   """)

   conn.commit()

   return conn

 

 

def save_case(case):

   with db() as conn:

       conn.execute("""

           INSERT INTO cases(case_id,payload,updated_at)

           VALUES(?,?,?)

           ON CONFLICT(case_id) DO UPDATE SET

           payload=excluded.payload,

           updated_at=excluded.updated_at

       """, (

           case["case_id"],

           json.dumps(case, ensure_ascii=False, default=str),

           datetime.now().isoformat(timespec="seconds")

       ))

 

 

def get_case(case_id):

   with db() as conn:

       row = conn.execute(

           "SELECT payload FROM cases WHERE case_id=?",

           (case_id,)

       ).fetchone()

   return json.loads(row[0]) if row else None

 

 

def get_all_cases():

   with db() as conn:

       rows = conn.execute(

           "SELECT payload FROM cases ORDER BY updated_at DESC"

       ).fetchall()

   return [json.loads(row[0]) for row in rows]

 

 

def save_review(case_id, review):

   with db() as conn:

       conn.execute("""

           INSERT INTO reviews(

               case_id,review_date,clinician,role,disposition,

               assessment,plan,followup_date,created_at

           ) VALUES(?,?,?,?,?,?,?,?,?)

       """, (

           case_id,

           review["review_date"],

           review["clinician"],

           review["role"],

           review["disposition"],

           review["assessment"],

           review["plan"],

           review["followup_date"],

           datetime.now().isoformat(timespec="seconds")

       ))

 

 

def get_reviews(case_id):

   with db() as conn:

       rows = conn.execute("""

           SELECT review_date,clinician,role,disposition,

           assessment,plan,followup_date,created_at

           FROM reviews WHERE case_id=?

           ORDER BY id DESC

       """, (case_id,)).fetchall()

 

   columns = [

       "Review date","Clinician","Role","Disposition",

       "Assessment","Plan","Follow-up date","Created"

   ]

   return pd.DataFrame(rows, columns=columns)

 

 

# ============================================================

# 5. SESSION STATE AND CASE STRUCTURE

# ============================================================

 

def blank_answers():

   return {

       qid: {"question": question, "answer": "", "section": section}

       for section, items in FULL_QUESTIONNAIRE.items()

       for qid, question in items

   }

 

 

def new_case(case_id):

   return {

       "case_id": case_id,

       "registration": {},

       "consent": {},

       "questionnaire": blank_answers(),

       "questionnaire_version": "Full 90-item + PDF-derived mapped items",

       "measurements": {},

       "doctor_review": {},

       "data_status": "User-entered / imported; verify source"

   }

 

 

if "active_case" not in st.session_state:

   st.session_state.active_case = "CASE-001"

 

if "case" not in st.session_state:

   existing = get_case(st.session_state.active_case)

   st.session_state.case = existing if existing else new_case(

       st.session_state.active_case

   )

 

if "ai_result" not in st.session_state:

   st.session_state.ai_result = None

 

 

def save_active():

   st.session_state.case["case_id"] = st.session_state.active_case

   save_case(st.session_state.case)

 

 

def set_active_case(case_id):

   existing = get_case(case_id)

   if existing:

       st.session_state.active_case = case_id

       st.session_state.case = existing

   else:

       st.session_state.active_case = case_id

       st.session_state.case = new_case(case_id)

 

 

# ============================================================

# 6. HELPER FUNCTIONS

# ============================================================

 

def answer_value(qid):

   return st.session_state.case["questionnaire"].get(

       qid, {}

   ).get("answer", "")

 

 

def update_answer(qid, question, section, value):

   st.session_state.case["questionnaire"][qid] = {

       "question": question,

       "section": section,

       "answer": value

   }

 

 

def safe_float(value):

   try:

       return float(value)

   except (TypeError, ValueError):

       return None

 

 

def calculate_measurements(measurements):

   height = safe_float(measurements.get("Height (cm)"))

   weight = safe_float(measurements.get("Weight (kg)"))

   waist = safe_float(measurements.get("Waist circumference (cm)"))

 

   result = dict(measurements)

 

   if height and weight and height > 0:

       bmi = weight / ((height / 100) ** 2)

       result["BMI (kg/m²)"] = round(bmi, 2)

   else:

       result["BMI (kg/m²)"] = None

 

   if height and waist and height > 0 and waist > 0:

       result["Waist-to-height ratio"] = round(waist / height, 3)

   else:

       result["Waist-to-height ratio"] = None

 

   return result

 

 

def completeness(case):

   answers = case.get("questionnaire", {})

   total = len(answers)

   completed = sum(

       1 for value in answers.values()

       if str(value.get("answer", "")).strip()

   )

   return completed, total

 

 

def flatten_case(case):

   row = {

       "case_id": case.get("case_id"),

       "data_status": case.get("data_status", "")

   }

 

   for group in ["registration", "measurements"]:

       for key, value in case.get(group, {}).items():

           row[f"{group}.{key}"] = value

 

   for qid, item in case.get("questionnaire", {}).items():

       row[qid] = item.get("answer", "")

 

   return row

 

 

def case_to_json(case):

   return json.dumps(case, ensure_ascii=False, indent=2, default=str)

 

 

def import_row_to_case(row):

   case_id = str(row.get("case_id", "")).strip()

   if not case_id or case_id.lower() == "nan":

       return None

 

   case = new_case(case_id)

 

   # Supports a JSON payload column for full fidelity.

   payload = row.get("payload")

   if isinstance(payload, str) and payload.strip():

       try:

           parsed = json.loads(payload)

           if isinstance(parsed, dict) and parsed.get("case_id"):

               return parsed

       except Exception:

           pass

 

   for column, value in row.items():

       if pd.isna(value):

           continue

 

       if column.startswith("registration."):

           case["registration"][column.split(".", 1)[1]] = value

       elif column.startswith("measurements."):

           case["measurements"][column.split(".", 1)[1]] = value

       elif column in case["questionnaire"]:

           q = case["questionnaire"][column]

           q["answer"] = str(value)

 

   case["data_status"] = "Imported dataset — source should be verified"

   return case

 

 

# ============================================================

# 7. NAVIGATION

# ============================================================

 

PAGES = [

   "🏡 Home",

   "🧭 Working Algorithm",

   "🪪 Case Registration",

   "📝 Questionnaire",

   "📏 Measurements & Results",

   "🔗 Clinical Care Linkage",

   "🩺 Doctor Portal",

   "🤖 AI Assistant",

   "🗂️ Data Manager",

   "📚 About the Research"

]

 

st.sidebar.markdown("## 👶🏻 KID-METABO SMART")

st.sidebar.caption("Pediatric metabolic-health research framework")

 

page = st.sidebar.radio("Navigate", PAGES)

 

st.sidebar.divider()

st.sidebar.write("**Active case**")

st.sidebar.code(st.session_state.active_case)

 

completed, total = completeness(st.session_state.case)

st.sidebar.progress(completed / total if total else 0)

st.sidebar.caption(f"{completed} of {total} full-questionnaire items completed")

 

if st.sidebar.button("Save current case", use_container_width=True):

   save_active()

   st.sidebar.success("Case saved")

 

 

# ============================================================

# 8. HOME

# ============================================================

 

if page == "🏡 Home":

 

   st.markdown("""

   <div class="hero">

     <h1>👶🏻 KID-METABO SMART</h1>

     <h2>Small steps. Stronger futures.</h2>

     <p>

     An AI-assisted digital framework for pediatric metabolic-risk

     screening and personalized family guidance in Kazakhstan.

     </p>

   </div>

   """, unsafe_allow_html=True)

 

   st.write("")

   st.subheader("A connected approach to pediatric metabolic health")

 

   cols = st.columns(4)

 

   cards = [

       ("🧩","Understand","Explore family, lifestyle and social context."),

       ("📏","Measure","Record standardized pediatric anthropometry."),

       ("🔗","Connect","Link responses to appropriate clinical review."),

       ("🤝","Support","Help families and clinicians communicate.")

   ]

 

   for col, card in zip(cols, cards):

       with col:

           st.markdown(

               f"""

               <div class="feature">

               <h2>{card[0]}</h2>

               <h3>{card[1]}</h3>

               <p>{card[2]}</p>

               </div>

               """,

               unsafe_allow_html=True

           )

 

   st.divider()

   st.subheader("Platform overview")

 

   st.write("""

   KID-METABO SMART is designed to connect parent-assisted

   questionnaire information, pediatric measurements, transparent

   calculations, clinical review and family-centred guidance.

   """)

 

   a, b, c = st.columns(3)

   a.metric("Questionnaire items", "90 + mapped PDF items")

   b.metric("Age range", "5–17 years")

   c.metric("AI architecture", "3 layers")

 

   st.subheader("Current case")

   st.write(f"Case ID: `{st.session_state.active_case}`")

   st.write(f"Questionnaire completeness: **{completed}/{total}**")

 

   st.info(

       "Start by registering a coded case, recording consent status, "

       "and entering the questionnaire responses."

   )

 

 

# ============================================================

# 9. WORKING ALGORITHM

# ============================================================

 

elif page == "🧭 Working Algorithm":

 

   st.title("🧭 KID-METABO SMART — Working Algorithm")

 

   steps = [

       ("1. Case registration",

        "Assign a unique coded case ID. Avoid entering direct identifiers."),

       ("2. Consent and assent",

        "Document ethics-approved parent/guardian consent and age-appropriate child assent."),

       ("3. Questionnaire",

        "Collect parent-assisted lifestyle, family-history, medical and social context."),

       ("4. Data quality review",

        "Check missing, inconsistent or unclear responses."),

       ("5. Anthropometry",

        "Record height, weight and other approved measurements using standardized methods."),

       ("6. Transparent calculations",

        "Calculate raw BMI and waist-to-height ratio when measurements are available."),

       ("7. Clinical care linkage",

        "Connect reported responses with possible clinical relevance and appropriate review."),

       ("8. Clinician review",

        "A qualified clinician reviews the information and determines disposition."),

       ("9. Family guidance",

        "Provide non-stigmatising, practical, family-centred education."),

       ("10. Follow-up",

        "Record clinician-directed follow-up and review history.")

   ]

 

   for title, description in steps:

       with st.container(border=True):

           st.markdown(f"### {title}")

           st.write(description)

 

   st.warning(

       "This is a proposed research workflow. It is not a validated "

       "clinical decision rule and does not independently classify risk."

   )

 

 

# ============================================================

# 10. CASE REGISTRATION

# ============================================================

 

elif page == "🪪 Case Registration":

 

   st.title("🪪 Case Registration")

 

   current = st.session_state.case

   registration = current.get("registration", {})

   consent = current.get("consent", {})

 

   with st.form("registration_form"):

 

       case_id = st.text_input(

           "Coded case ID",

           value=st.session_state.active_case

       )

 

       respondent = st.selectbox(

           "Respondent",

           ["Mother","Father","Grandparent","Other caregiver",

            "Child and caregiver together","Other"]

       )

 

       age = st.number_input(

           "Child age (years)",

           min_value=5,

           max_value=17,

           value=int(registration.get("Age (years)", 5))

       )

 

       sex = st.selectbox(

           "Sex variable for selected growth reference",

           ["Female","Male","Not recorded / requires review"]

       )

 

       region = st.selectbox(

           "Region",

           ["Almaty","Astana","Shymkent","Other"]

       )

 

       settlement = st.selectbox(

           "Settlement",

           ["Urban","Rural","Other / not recorded"]

       )

 

       language = st.selectbox(

           "Preferred language",

           ["Kazakh","Russian","English","Other"]

       )

 

       consent_status = st.selectbox(

           "Consent documentation status",

           [

               "Not recorded",

               "Parent / guardian consent documented",

               "Consent not obtained",

               "Not applicable — software demonstration"

           ]

       )

 

       assent_status = st.selectbox(

           "Child assent status, where applicable",

           [

               "Not recorded",

               "Assent documented",

               "Assent not obtained",

               "Not applicable"

           ]

       )

 

       submitted = st.form_submit_button(

           "Save registration",

           use_container_width=True

       )

 

   if submitted:

 

       if not case_id.strip():

           st.error("A coded case ID is required.")

       else:

           st.session_state.active_case = case_id.strip()

 

           if get_case(case_id.strip()) is None:

               st.session_state.case = new_case(case_id.strip())

 

           st.session_state.case["registration"] = {

               "Respondent": respondent,

               "Age (years)": int(age),

               "Sex for growth-reference selection": sex,

               "Region": region,

               "Settlement": settlement,

               "Preferred language": language

           }

 

           st.session_state.case["consent"] = {

               "Consent status": consent_status,

               "Assent status": assent_status,

               "Date recorded": str(date.today())

           }

 

           save_active()

           st.success("Registration saved.")

           st.rerun()

 

   st.subheader("Current registration")

   st.json(st.session_state.case.get("registration", {}))

 

   st.subheader("Consent record")

   st.json(st.session_state.case.get("consent", {}))

 

 

# ============================================================

# 11. QUESTIONNAIRE

# ============================================================

 

elif page == "📝 Questionnaire":

 

   st.title("📝 Integrated Questionnaire")

 

   st.write(f"Active case: `{st.session_state.active_case}`")

 

   instrument = st.radio(

       "Questionnaire mode",

       [

           "Full 90-item questionnaire",

           "PDF-derived focused items",

           "Both instruments"

       ],

       horizontal=False

   )

 

   st.caption(

       "The PDF-derived questions are mapped to overlapping full "

       "questionnaire items. Where a mapping exists, the same answer "

       "is used rather than asking the same question twice."

   )

 

   def question_widget(qid, question, section):

       current = answer_value(qid)

 

       value = st.text_area(

           f"{qid}. {question}",

           value=str(current),

           key=f"answer_{qid}",

           height=70

       )

 

       update_answer(qid, question, section, value)

 

   if instrument in [

       "Full 90-item questionnaire",

       "Both instruments"

   ]:

 

       st.subheader("Full questionnaire")

 

       for section, items in FULL_QUESTIONNAIRE.items():

 

           with st.expander(

               f"{section} ({len(items)} items)",

               expanded=False

           ):

               for qid, question in items:

                   question_widget(qid, question, section)

 

   if instrument in [

       "PDF-derived focused items",

       "Both instruments"

   ]:

 

       st.subheader("PDF-derived focused item bank")

 

       for section, items in PDF_QUESTIONNAIRE.items():

 

           with st.expander(section, expanded=False):

 

               for pdf_id, question, mapped_id in items:

 

                   st.markdown(f"**{pdf_id}. {question}**")

 

                   st.caption(

                       f"Mapped to full questionnaire item: {mapped_id}"

                   )

 

                   if "/" in mapped_id:

                       linked = mapped_id.split("/")

                       linked_answers = [

                           answer_value(x.strip()) for x in linked

                       ]

                       st.write(

                           "Linked responses: " +

                           " | ".join(str(x) for x in linked_answers)

                       )

                   else:

                       st.write(

                           answer_value(mapped_id) or

                           "No response entered yet."

                       )

 

   if st.button("Save questionnaire responses", use_container_width=True):

       save_active()

       st.success("Questionnaire responses saved.")

 

   completed, total = completeness(st.session_state.case)

   st.progress(completed / total if total else 0)

   st.write(f"Completed: {completed} / {total} full questionnaire items")

 

 

# ============================================================

# 12. MEASUREMENTS AND RESULTS

# ============================================================

 

elif page == "📏 Measurements & Results":

 

   st.title("📏 Measurements & Results")

 

   m = st.session_state.case.get("measurements", {})

 

   with st.form("measurements_form"):

 

       col1, col2 = st.columns(2)

 

       with col1:

           age = st.number_input(

               "Age (years)",

               min_value=5.0,

               max_value=17.99,

               value=float(m.get("Age (years)", 5.0)),

               step=0.1

           )

 

           sex = st.selectbox(

               "Sex for growth-reference selection",

               ["Female","Male","Not recorded / requires review"]

           )

 

           height = st.number_input(

               "Height (cm)",

               min_value=0.0,

               max_value=220.0,

               value=float(m.get("Height (cm)", 0.0)),

               step=0.1

           )

 

           weight = st.number_input(

               "Weight (kg)",

               min_value=0.0,

               max_value=200.0,

               value=float(m.get("Weight (kg)", 0.0)),

               step=0.1

           )

 

           waist = st.number_input(

               "Waist circumference (cm; optional)",

               min_value=0.0,

               max_value=200.0,

               value=float(m.get("Waist circumference (cm)", 0.0) or 0.0),

               step=0.1

           )

 

       with col2:

           sbp = st.number_input(

               "Systolic BP (mmHg; optional)",

               min_value=0,

               max_value=250,

               value=int(m.get("Systolic BP (mmHg)", 0) or 0)

           )

 

           dbp = st.number_input(

               "Diastolic BP (mmHg; optional)",

               min_value=0,

               max_value=160,

               value=int(m.get("Diastolic BP (mmHg)", 0) or 0)

           )

 

           measurement_date = st.date_input(

               "Measurement date",

               value=date.today()

           )

 

           entered_by = st.selectbox(

               "Entered by",

               ["Healthcare professional","Research staff","Other"]

           )

 

           measurement_method = st.text_input(

               "Measurement method / notes",

               value=str(m.get("Measurement method / notes", ""))

           )

 

       save_measurement = st.form_submit_button(

           "Calculate and save",

           use_container_width=True

       )

 

   if save_measurement:

 

       if height <= 0 or weight <= 0:

           st.error("Enter a valid height and weight.")

       else:

 

           measurements = {

               "Age (years)": age,

               "Sex for reference": sex,

               "Height (cm)": height,

               "Weight (kg)": weight,

               "Waist circumference (cm)": waist if waist > 0 else None,

               "Systolic BP (mmHg)": sbp if sbp > 0 else None,

               "Diastolic BP (mmHg)": dbp if dbp > 0 else None,

               "Measurement date": str(measurement_date),

               "Entered by": entered_by,

               "Measurement method / notes": measurement_method

           }

 

           st.session_state.case["measurements"] = (

               calculate_measurements(measurements)

           )

 

           save_active()

           st.success("Measurements saved.")

           st.rerun()

 

   m = st.session_state.case.get("measurements", {})

 

   st.subheader("Calculated results")

 

   bmi = m.get("BMI (kg/m²)")

   whtr = m.get("Waist-to-height ratio")

 

   a, b, c = st.columns(3)

 

   a.metric(

       "BMI",

       f"{bmi:.2f} kg/m²" if bmi is not None else "Not available"

   )

 

   b.metric(

       "Waist-to-height ratio",

       str(whtr) if whtr is not None else "Not available"

   )

 

   c.metric(

       "Measurement date",

       str(m.get("Measurement date", "Not recorded"))

   )

 

   st.latex(

       r"\mathrm{BMI} = "

       r"\frac{\mathrm{Weight\ (kg)}}{\mathrm{Height\ (m)}^2}"

   )

 

   st.json(m)

 

   st.warning(

       "BMI in children must be interpreted using age- and sex-specific "

       "pediatric growth references. This application does not calculate "

       "WHO BMI-for-age z-scores or assign weight categories. Do not use "

       "adult BMI cut-offs. Blood pressure values are stored but are not "

       "automatically interpreted."

   )

 

   st.subheader("Data completeness")

 

   completed, total = completeness(st.session_state.case)

 

   st.write(f"Questionnaire: {completed}/{total} items completed")

   st.write(

       "Measurements: " +

       ("Recorded" if m else "Not recorded")

   )

 

   st.download_button(

       "Download current case report (JSON)",

       data=case_to_json(st.session_state.case),

       file_name=f"{st.session_state.active_case}_report.json",

       mime="application/json"

   )

 

 

# ============================================================

# 13. CLINICAL CARE LINKAGE

# ============================================================

 

elif page == "🔗 Clinical Care Linkage":

 

   st.title("🔗 Clinical Care Linkage")

 

   st.write(

       "This module connects reported questionnaire responses "

       "with possible clinical relevance and suggested review."

   )

 

   st.info(

       "A questionnaire response is not a diagnosis. These prompts "

       "do not independently determine clinical disposition."

   )

 

   answers = st.session_state.case.get("questionnaire", {})

 

   for qid, info in CLINICAL_LINKAGE.items():

 

       answer = answers.get(qid, {}).get("answer", "")

 

       with st.expander(

           f"{qid} — {info[0]}",

           expanded=False

       ):

 

           st.write(f"**Reported answer:** {answer or 'Not recorded'}")

           st.write(f"**Clinical relevance:** {info[1]}")

           st.write(f"**Suggested next step:** {info[2]}")

           st.write(f"**Responsible professional:** {info[3]}")

 

   st.subheader("Clinician disposition")

 

   st.write(

       "The final disposition must be determined by a qualified "

       "healthcare professional after reviewing the child and context."

   )

 

 

# ============================================================

# 14. DOCTOR PORTAL

# ============================================================

 

elif page == "🩺 Doctor Portal":

 

   st.title("🩺 Doctor Portal")

 

   st.subheader(f"Case: {st.session_state.active_case}")

 

   st.write("Review the questionnaire, measurements and clinical prompts.")

 

   with st.expander("Registration"):

       st.json(st.session_state.case.get("registration", {}))

 

   with st.expander("Measurements"):

       st.json(st.session_state.case.get("measurements", {}))

 

   with st.expander("Questionnaire responses"):

       st.json(st.session_state.case.get("questionnaire", {}))

 

   with st.form("doctor_review_form"):

 

       clinician = st.text_input("Clinician name / identifier")

 

       role = st.selectbox(

           "Professional role",

           [

               "Pediatrician",

               "Family physician",

               "Nurse",

               "Dietitian",

               "Research reviewer",

               "Other"

           ]

       )

 

       disposition = st.selectbox(

           "Clinical disposition",

           [

               "Not yet reviewed",

               "Routine follow-up",

               "Further clinical assessment recommended",

               "Urgent assessment advised",

               "No further action documented",

               "Other — specify in notes"

           ]

       )

 

       assessment = st.text_area(

           "Independent clinical assessment",

           height=130

       )

 

       plan = st.text_area(

           "Clinician-directed plan / investigations / advice",

           height=130

       )

 

       followup = st.date_input(

           "Follow-up date",

           value=date.today()

       )

 

       submitted = st.form_submit_button(

           "Save clinical review",

           use_container_width=True

       )

 

   if submitted:

 

       review = {

           "review_date": str(date.today()),

           "clinician": clinician,

           "role": role,

           "disposition": disposition,

           "assessment": assessment,

           "plan": plan,

           "followup_date": str(followup)

       }

 

       save_review(st.session_state.active_case, review)

 

       st.session_state.case["doctor_review"] = review

       save_active()

 

       st.success("Clinical review saved.")

 

   st.divider()

   st.subheader("Review history")

 

   history = get_reviews(st.session_state.active_case)

 

   if history.empty:

       st.info("No review history has been recorded for this case.")

   else:

       st.dataframe(history, use_container_width=True)

 

 

# ============================================================

# 15. THREE-LAYER AI ASSISTANT

# ============================================================

 

elif page == "🤖 AI Assistant":

 

   st.title("🤖 AI Assistant")

 

   st.write(

       "Case-specific explanations using structured questionnaire "

       "responses and recorded measurements."

   )

 

   audience = st.radio(

       "Explanation style",

       [

           "Parent / caregiver explanation",

           "Clinician-oriented summary"

       ],

       horizontal=True

   )

 

   request = st.text_area(

       "What would you like the assistant to explain?",

       value=(

           "Summarise the reported lifestyle and family context, "

           "identify missing information, and list neutral questions "

           "a clinician may wish to clarify."

       )

   )

 

   current_case = st.session_state.case

 

   def make_prompt():

 

       safety = """

You are an educational explanation assistant for KID-METABO SMART.

 

Mandatory safeguards:

- Do not diagnose any child.

- Do not classify pediatric obesity or metabolic syndrome.

- Do not create a risk score.

- Do not apply adult BMI cut-offs.

- Do not invent BMI-for-age z-scores.

- Do not independently interpret pediatric blood pressure.

- Do not prescribe medicines, supplements or restrictive diets.

- Do not invent missing data.

- Distinguish reported information from clinical interpretation.

- Suggest clinician review where appropriate.

- Use respectful, non-stigmatising language.

- Protect confidentiality.

- Do not claim this research prototype is clinically validated.

"""

 

       if audience.startswith("Parent"):

           style = """

Explain in plain, supportive language for a parent or caregiver.

Avoid frightening or blaming language.

Focus on what was reported, what information is missing,

and what questions the family may discuss with a clinician.

"""

       else:

           style = """

Write a concise structured clinical-support summary.

Use headings:

1. Reported information

2. Missing information

3. Potential areas for review

4. Neutral clarification questions

5. Limitations

Do not make a diagnosis or independent disposition decision.

"""

 

       return (

           safety + "\n" + style +

           "\nUSER REQUEST:\n" + request +

           "\n\nSTRUCTURED CASE DATA:\n" +

           json.dumps(current_case, ensure_ascii=False, default=str)

       )

 

   def gemini_response(prompt):

 

       from google import genai

 

       key = st.secrets.get("GEMINI_API_KEY", "")

 

       if not key:

           raise RuntimeError("Gemini API key not configured.")

 

       model = st.secrets.get(

           "GEMINI_MODEL",

           "gemini-3.5-flash-lite"

       )

 

       client = genai.Client(api_key=key)

 

       response = client.models.generate_content(

           model=model,

           contents=prompt

       )

 

       if not response.text:

           raise RuntimeError("Gemini returned no text.")

 

       return response.text

 

   def groq_response(prompt):

 

       from groq import Groq

 

       key = st.secrets.get("GROQ_API_KEY", "")

 

       if not key:

           raise RuntimeError("Groq API key not configured.")

 

       model = st.secrets.get(

           "GROQ_MODEL",

           "llama-3.3-70b-versatile"

       )

 

       client = Groq(api_key=key)

 

       response = client.chat.completions.create(

           model=model,

           messages=[

               {

                   "role": "system",

                   "content": (

                       "You are a safe educational assistant. "

                       "Follow all clinical safety rules in the user prompt."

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

 

       answer = response.choices[0].message.content

 

       if not answer:

           raise RuntimeError("Groq returned no text.")

 

       return answer

 

   def local_summary():

 

       case = st.session_state.case

 

       answers = case.get("questionnaire", {})

       measurements = case.get("measurements", {})

 

       lines = [

           "# Local structured case summary",

           "",

           "This summary was assembled locally without an external AI service.",

           "",

           f"Case ID: {case.get('case_id')}",

           "",

           "## Registration"

       ]

 

       for key, value in case.get("registration", {}).items():

           lines.append(f"- {key}: {value}")

 

       lines.extend(["", "## Measurements"])

 

       for key, value in measurements.items():

           lines.append(f"- {key}: {value}")

 

       lines.extend(["", "## Questionnaire responses"])

 

       for qid, item in answers.items():

           answer = item.get("answer", "")

           if str(answer).strip():

               lines.append(

                   f"- {qid} ({item.get('section','')}): "

                   f"{item.get('question','')} — {answer}"

               )

 

       lines.extend([

           "",

           "## Clinical review reminders",

           "- Confirm the accuracy and completeness of recorded information.",

           "- Review growth measurements using validated pediatric references.",

           "- Assess reported symptoms clinically.",

           "- Consider family, school and social context.",

           "- Record clinician-directed disposition and follow-up.",

           "",

           "This local summary does not diagnose, score risk or prescribe treatment."

       ])

 

       return "\n".join(lines)

 

   if st.button("Generate explanation", use_container_width=True):

 

       prompt = make_prompt()

       result = None

       provider = None

       errors = []

 

       # Layer 1: Gemini

       try:

           with st.spinner("Trying Gemini..."):

               result = gemini_response(prompt)

               provider = "Gemini"

       except Exception as exc:

           errors.append("Gemini: " + str(exc))

 

       # Layer 2: Groq

       if result is None:

           try:

               with st.spinner("Gemini unavailable. Switching to Groq..."):

                   result = groq_response(prompt)

                   provider = "Groq backup"

           except Exception as exc:

               errors.append("Groq: " + str(exc))

 

       # Layer 3: Local summary

       if result is None:

           result = local_summary()

           provider = "Local structured summary"

 

       st.session_state.ai_result = {

           "answer": result,

           "provider": provider,

           "errors": errors

       }

 

   if st.session_state.ai_result:

 

       output = st.session_state.ai_result

 

       if output["provider"] == "Gemini":

           st.success("Generated by Gemini.")

       elif output["provider"] == "Groq backup":

           st.info("Gemini unavailable. Generated by Groq.")

       else:

           st.warning(

               "Both external providers were unavailable. "

               "Showing local structured summary."

           )

 

       st.markdown(output["answer"])

 

       st.caption("Provider: " + output["provider"])

 

       with st.expander("Technical details"):

           for error in output["errors"]:

               st.write(error)

 

   st.caption(

       "AI explanations are educational support only. "

       "A clinician remains responsible for assessment and decisions."

   )

 

 

# ============================================================

# 16. DATA MANAGER

# ============================================================

 

elif page == "🗂️ Data Manager":

 

   st.title("🗂️ Data Manager")

 

   st.write(

       "Import actual anonymized records, manage cases, export datasets "

       "and create backups."

   )

 

   all_cases = get_all_cases()

 

   a, b = st.columns(2)

   a.metric("Saved cases", len(all_cases))

   b.metric("Active case", st.session_state.active_case)

 

   st.divider()

   st.subheader("Import CSV or Excel")

 

   uploaded = st.file_uploader(

       "Upload anonymized CSV or Excel file",

       type=["csv","xlsx"],

       key="data_import"

   )

 

   if uploaded:

 

       try:

           if uploaded.name.lower().endswith(".csv"):

               df = pd.read_csv(uploaded)

           else:

               df = pd.read_excel(uploaded)

 

           st.write("Preview")

           st.dataframe(df.head(10), use_container_width=True)

 

           st.write(f"Rows found: **{len(df)}**")

 

           st.info(

               "Expected format: one row per case with a case_id column. "

               "Use columns such as A1, B4, C6, registration.Age (years), "

               "measurements.Height (cm), or a payload column containing "

               "a complete KID-METABO JSON case."

           )

 

           if st.button("Import records", use_container_width=True):

 

               imported = 0

               skipped = 0

 

               for _, row in df.iterrows():

 

                   record = import_row_to_case(row.to_dict())

 

                   if record is None:

                       skipped += 1

                       continue

 

                   save_case(record)

                   imported += 1

 

               st.success(

                   f"Imported or updated {imported} cases. "

                   f"Skipped {skipped} rows."

               )

 

               st.rerun()

 

       except Exception as exc:

           st.error(f"Import failed: {exc}")

 

   st.divider()

   st.subheader("Export saved records")

 

   all_cases = get_all_cases()

 

   if all_cases:

 

       flat = pd.DataFrame([flatten_case(x) for x in all_cases])

 

       csv_data = flat.to_csv(index=False).encode("utf-8-sig")

 

       st.download_button(

           "Download all cases as CSV",

           data=csv_data,

           file_name="KID_METABO_all_cases.csv",

           mime="text/csv",

           use_container_width=True

       )

 

       excel_buffer = io.BytesIO()

 

       with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:

           flat.to_excel(

               writer,

               index=False,

               sheet_name="Cases"

           )

 

       st.download_button(

           "Download all cases as Excel",

           data=excel_buffer.getvalue(),

           file_name="KID_METABO_all_cases.xlsx",

           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",

           use_container_width=True

       )

 

       json_backup = json.dumps(

           all_cases,

           ensure_ascii=False,

           indent=2,

           default=str

       )

 

       st.download_button(

           "Download full JSON backup",

           data=json_backup,

           file_name="KID_METABO_full_backup.json",

           mime="application/json",

           use_container_width=True

       )

 

   else:

       st.info("No saved cases are currently in the database.")

 

   st.divider()

   st.subheader("Restore JSON backup")

 

   backup_file = st.file_uploader(

       "Upload a KID-METABO JSON backup",

       type=["json"],

       key="json_restore"

   )

 

   if backup_file:

 

       if st.button("Restore backup", use_container_width=True):

 

           try:

               backup = json.loads(

                   backup_file.getvalue().decode("utf-8")

               )

 

               if isinstance(backup, dict):

                   backup = [backup]

 

               if not isinstance(backup, list):

                   raise ValueError("Invalid backup structure.")

 

               restored = 0

 

               for case in backup:

                   if (

                       isinstance(case, dict)

                       and case.get("case_id")

                       and isinstance(case.get("questionnaire", {}), dict)

                   ):

                       save_case(case)

                       restored += 1

 

               st.success(f"Restored {restored} cases.")

               st.rerun()

 

           except Exception as exc:

               st.error(f"Restore failed: {exc}")

 

   st.divider()

   st.subheader("Open an existing case")

 

   case_ids = [x.get("case_id") for x in get_all_cases()]

 

   if case_ids:

 

       selected = st.selectbox(

           "Select case",

           case_ids,

           index=(

               case_ids.index(st.session_state.active_case)

               if st.session_state.active_case in case_ids

               else 0

           )

       )

 

       if st.button("Open selected case"):

           set_active_case(selected)

           st.success("Case opened.")

           st.rerun()

 

 

# ============================================================

# 17. ABOUT THE RESEARCH

# ============================================================

 

elif page == "📚 About the Research":

 

   st.title("📚 About the Research")

 

   st.header("Research title")

 

   st.write("""

   **KID-METABO SMART: Development of an AI-Assisted Digital

   Framework for Pediatric Metabolic-Risk Screening and

   Personalized Family Guidance in Kazakhstan.**

   """)

 

   st.header("Research problem")

 

   st.write("""

   Pediatric metabolic-health assessment requires consideration

   of growth, family history, lifestyle, sleep, physical activity,

   psychosocial wellbeing and the social environment.

 

   Information is often collected in separate settings. A structured

   digital framework may help organize these domains and connect

   family-reported information with appropriate clinician review.

   """)

 

   st.header("Research aim")

 

   st.write("""

   To develop a culturally adaptable, AI-assisted digital framework

   integrating lifestyle questionnaire findings, standardized

   pediatric anthropometry and clinician-led assessment to support

   personalized family guidance and appropriate clinical referral.

   """)

 

   st.header("Specific objectives")

 

   objectives = [

       "Identify relevant family, lifestyle, medical and environmental factors.",

       "Integrate the existing 90-item questionnaire with focused research items.",

       "Develop a structured digital case-registration and response workflow.",

       "Connect questionnaire responses with possible clinical relevance and next steps.",

       "Integrate transparent anthropometric calculations.",

       "Develop a clinician review, disposition and follow-up portal.",

       "Explore AI-assisted explanation with clinician oversight.",

       "Plan expert review, cognitive testing, usability assessment and future validation."

   ]

 

   for objective in objectives:

       st.markdown("- " + objective)

 

   st.header("Research methodology")

 

   st.write("""

   Proposed development stages:

 

   1. Instrument review and mapping.

   2. Expert review of questionnaire content.

   3. Cognitive interviews and cultural adaptation.

   4. Digital prototype development.

   5. Feasibility and usability assessment.

   6. Data-quality and workflow evaluation.

   7. Future validation after ethics approval.

   """)

 

   st.subheader("Questionnaire and measurement approach")

 

   st.write("""

   The application combines the existing 90-item questionnaire

   (Sections A–I) with the focused PDF-derived question bank.

   Overlapping questions are mapped to reduce duplicate data entry.

 

   The questionnaire is a proposed research instrument and should

   undergo expert review and cognitive testing before use as a

   formal research measure.

 

   Staff-only measurements should be recorded using standardized

   procedures. Pediatric BMI interpretation requires validated

   age- and sex-specific growth references.

   """)

 

   st.header("Data analysis plan")

 

   st.write("""

   Initial analysis should describe response distributions,

   missingness, feasibility, measurement completeness and domain

   patterns. Do not create arbitrary summed risk scores.

 

   For instrument evaluation, consider expert content review,

   cognitive interviews, test-retest reliability and appropriate

   agreement statistics. Heterogeneous checklist items should not

   automatically be treated as one reflective scale.

   """)

 

   st.header("Ethics and privacy")

 

   st.write("""

   Real research involving children requires institutional ethics

   approval, parent or guardian consent, age-appropriate child

   assent where applicable, secure data storage and an approved

   clinical referral pathway.

 

   Use coded identifiers and avoid entering direct personal

   identifiers. Do not upload identifiable child health information

   to external AI providers.

   """)

 

   st.header("Limitations")

 

   limitations = [

       "This is a research-stage prototype, not a validated diagnostic tool or medical device.",

       "The questionnaire has not yet been validated.",

       "No automatic pediatric BMI-for-age z-score is calculated.",

       "No pediatric blood-pressure interpretation is implemented.",

       "No automatic diagnosis or risk score is generated.",

       "AI explanations may be incomplete or incorrect and require clinician oversight.",

       "SQLite storage on Streamlit Community Cloud is not guaranteed to persist across rebuilds.",

       "The system does not replace clinical assessment."

   ]

 

   for item in limitations:

       st.markdown("- " + item)

 

   st.header("Future development")

 

   st.write("""

   Future work may include expert-panel review, cognitive testing,

   Kazakh and Russian adaptation, validated growth-reference

   integration, security assessment, approved data infrastructure,

   feasibility testing and prospective clinical validation.

   """)

 

   st.divider()

 

   st.header("Researcher")

 

   st.markdown("### SHAH PEERZADA FURQAN AHMAD")

   st.write("Student, 3rd Course")

   st.write("Asfendiyarov Kazakh National Medical University")

   st.write("Email: shahfurqan008@gmail.com")

   st.write("Instagram: @_furqan_1")

 

   st.header("Research Supervisor")

 

   st.markdown("### BISSEMBAYEVA ASSEL MARATOVNA")

   st.write("Email: Bisembayeva.a@kaznmu.kz")

 

   st.divider()

 

   st.info("""

   Research-stage prototype. It is not a validated diagnostic tool,

   medical device or independent clinical decision-maker.

   """)

 

 

# ============================================================

# 18. GLOBAL SAVE / FOOTER

# ============================================================

 

st.divider()

 

st.caption(

   "KID-METABO SMART • Pediatric metabolic-health research prototype"

   " • Case: " + st.session_state.active_case

)
