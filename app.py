import streamlit as st

import pandas as pd

import sqlite3

import json

import os

import io

import time
import gzip
import base64
import re
import math

from datetime import date, datetime, timedelta

 

# ============================================================

# KID-METABO

# Pediatric metabolic-health research prototype

# ============================================================

 

st.set_page_config(

   page_title="KID-METABO",

   page_icon="👶🏻",

   layout="wide",

   initial_sidebar_state="expanded"

)

 

DB_PATH = os.path.join(

   os.path.dirname(os.path.abspath(__file__)),

   "kid_metabo_records.db"

)

 

# ---------------- DESIGN ----------------

 

st.markdown(""" <style> @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap'); html, body, [class*="css"] { font-family: Nunito, sans-serif; } .stApp { background: linear-gradient(180deg,#f4fbff 0%,#fff9f1 100%); } h1,h2,h3 { color: #17324d; font-weight: 900 !important; } [data-testid="stSidebar"] { background: linear-gradient(180deg,#e4f7ff,#f1edff); } .hero { position: relative; overflow: hidden; padding: 35px; border-radius: 25px; color: white; background: linear-gradient(120deg,#22577a,#38a3a5,#80cfa9); box-shadow: 0 12px 30px #22577a22; } .hero h1,.hero h2,.hero p { color: white !important; } .hero h1 { font-size: clamp(2rem,5vw,3.5rem); } .feature { background: white; border: 1px solid #e4edf4; border-radius: 18px; padding: 18px; min-height: 145px; box-shadow: 0 5px 16px #1e415a0c; } .feature h3 { font-size: 1.1rem; } .banner { background: #e9f7f5; border-left: 5px solid #38a3a5; padding: 14px 18px; border-radius: 14px; } .hero-kicker { letter-spacing: .12em; text-transform: uppercase; font-size: .78rem; font-weight: 900; opacity: .9; } .hero-panel { background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.28); border-radius: 16px; padding: 14px 18px; } .home-card { background: white; border: 1px solid #e4edf4; border-radius: 18px; padding: 18px; min-height: 150px; box-shadow: 0 7px 22px #1e415a10; } .home-card .icon { font-size: 1.8rem; } .pulse-dot { display:inline-block; width:9px; height:9px; border-radius:50%; background:#7be0ad; margin-right:8px; box-shadow:0 0 0 5px #7be0ad33; } .small-note { font-size: .9rem; color: #536779; } div[data-testid="stMetric"] { background: white; padding: 14px; border-radius: 14px; border: 1px solid #e4edf4; } </style> """, unsafe_allow_html=True)

 

 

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

 

# Embedded 15-case development series, mapped from the supplied DOCX (90 items per case).
_BUILTIN_CASES_B64 = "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"

def builtin_case_series():
    return json.loads(gzip.decompress(base64.b64decode(_BUILTIN_CASES_B64)).decode("utf-8"))

def next_case_id():
    ids = [x.get("case_id", "") for x in get_all_cases()]
    with db() as conn:
        deleted = [row[0] for row in conn.execute("SELECT case_id FROM deleted_cases").fetchall()]
    nums = []
    for cid in ids + deleted:
        match = re.fullmatch(r"CASE-(\d+)", str(cid))
        if match:
            nums.append(int(match.group(1)))
    return f"CASE-{max(nums, default=0)+1:03d}"


def db():

   conn = sqlite3.connect(DB_PATH, timeout=30)

   conn.execute(""" CREATE TABLE IF NOT EXISTS cases ( case_id TEXT PRIMARY KEY, payload TEXT NOT NULL, updated_at TEXT NOT NULL ) """)

   conn.execute(""" CREATE TABLE IF NOT EXISTS deleted_cases ( case_id TEXT PRIMARY KEY, deleted_at TEXT NOT NULL ) """)

   conn.execute(""" CREATE TABLE IF NOT EXISTS reviews ( id INTEGER PRIMARY KEY AUTOINCREMENT, case_id TEXT NOT NULL, review_date TEXT, clinician TEXT, role TEXT, disposition TEXT, assessment TEXT, plan TEXT, followup_date TEXT, created_at TEXT ) """)

   conn.commit()

   return conn

 

 

def save_case(case):

   with db() as conn:

       conn.execute(""" INSERT INTO cases(case_id,payload,updated_at) VALUES(?,?,?) ON CONFLICT(case_id) DO UPDATE SET payload=excluded.payload, updated_at=excluded.updated_at """, (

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

 

 

def delete_case_record(case_id):
   """Delete a case and its review history; tombstone prevents demo-case reseeding."""
   with db() as conn:
       conn.execute("DELETE FROM cases WHERE case_id=?", (case_id,))
       conn.execute("DELETE FROM reviews WHERE case_id=?", (case_id,))
       conn.execute(
           "INSERT OR REPLACE INTO deleted_cases(case_id, deleted_at) VALUES(?,?)",
           (case_id, datetime.now().isoformat(timespec="seconds"))
       )


def seed_builtin_cases():
   """Insert built-in development profiles without resurrecting deleted records."""
   existing = {x.get("case_id") for x in get_all_cases()}
   with db() as conn:
       deleted = {row[0] for row in conn.execute("SELECT case_id FROM deleted_cases").fetchall()}
   added = 0
   for case in builtin_case_series():
       cid = case.get("case_id")
       if cid not in existing and cid not in deleted:
           save_case(case)
           added += 1
   return added


def save_review(case_id, review):

   with db() as conn:

       conn.execute(""" INSERT INTO reviews( case_id,review_date,clinician,role,disposition, assessment,plan,followup_date,created_at ) VALUES(?,?,?,?,?,?,?,?,?) """, (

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

       rows = conn.execute(""" SELECT review_date,clinician,role,disposition, assessment,plan,followup_date,created_at FROM reviews WHERE case_id=? ORDER BY id DESC """, (case_id,)).fetchall()

 

   columns = [

       "Review date","Clinician","Role","Disposition",

       "Assessment","Plan","Follow-up date","Created"

   ]

   return pd.DataFrame(rows, columns=columns)

 

 

# ============================================================

# 5. SESSION STATE AND CASE STRUCTURE

# ============================================================

 

seed_builtin_cases()

# Mentor-provided, de-identified Aksai case portfolio (source versioned for safe seeding).
_AKSAI_PORTFOLIO_B64 = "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"

def aksai_portfolio_cases():
    return json.loads(gzip.decompress(base64.b64decode(_AKSAI_PORTFOLIO_B64)).decode("utf-8"))

def seed_aksai_portfolio_cases():
    """Add the six supplied records; replace only the original built-in demo profiles."""
    added = 0
    with db() as conn:
        deleted = {row[0] for row in conn.execute("SELECT case_id FROM deleted_cases").fetchall()}
    for record in aksai_portfolio_cases():
        cid = record.get("case_id")
        existing = get_case(cid)
        if cid in deleted:
            continue
        if existing is None or existing.get("data_status") == "Development case profile":
            save_case(record)
            added += 1
    return added

seed_aksai_portfolio_cases()


def prepare_case016_demo_record(case):
   """Prepare a session-local, source-grounded demonstration copy of CASE-016."""
   prepared = json.loads(json.dumps(case, ensure_ascii=False, default=str))
   if str(prepared.get("case_id", "")).upper() != "CASE-016":
       return prepared
   prepared.setdefault("quick_answers", {})
   q = prepared.get("questionnaire", {})
   quick_map = {
       "D3": "1 portion", "D4": "0–1 portion", "D5": "5–7 days",
       "E1": "1–2 days", "F1": "2–4 hours", "G3": "7–8 hours",
       "C6": "No", "H5": "Yes",
   }
   for qid, value in quick_map.items():
       if not prepared["quick_answers"].get(qid) and q.get(qid, {}).get("answer"):
           prepared["quick_answers"][qid] = value
   if not prepared.get("metabo_reset"):
       family_priority = prepared.get("clinical_context", {}).get("Family priority", "")
       family_change = q.get("I6", {}).get("answer", "")
       prepared["metabo_reset"] = {
           "start_date": str(date.today()),
           "main_goal": "Build a balanced routine across all areas",
           "nutrition_goal": "Reduce frequent sugary drinks",
           "activity_goal": "Plan active family time",
           "sleep_goal": "Review sleep duration and quality",
           "screen_goal": "Add movement breaks during long sitting",
           "support": "Combination of these",
           "family_note": family_priority,
           "family_goal": family_change,
           "goal_baseline": "Source questionnaire: sweetened drinks 6 days/week; activity ≥60 minutes on 1 day/week.",
           "goal_target": "Discuss and confirm a realistic family target; the source preference mentions replacing weekday sweetened drinks and a 20-minute family walk after dinner 4 days/week.",
           "goal_review_date": str(date.today() + timedelta(days=28)),
           "goal_progress_status": "Not started",
           "goal_progress_note": "",
           "status": "Draft for discussion — family/clinician confirmation pending",
           "weekly_checkins": {},
           "demo_draft": True,
       }
   return prepared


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
   # Every new public visitor starts from the same preloaded conference demonstration.
   st.session_state.active_case = "CASE-016" if get_case("CASE-016") else next_case_id()

if "case" not in st.session_state:
   existing = get_case(st.session_state.active_case)
   if existing:
       st.session_state.case = prepare_case016_demo_record(existing)
   else:
       st.session_state.case = new_case(st.session_state.active_case)

if "ai_result" not in st.session_state:

   st.session_state.ai_result = None

 

 

def save_active():
   st.session_state.case["case_id"] = st.session_state.active_case
   if st.session_state.active_case == "CASE-016":
       # Visitor edits remain isolated to that visitor's Streamlit session.
       st.session_state["case016_session_changes"] = True
       return
   save_case(st.session_state.case)


def set_active_case(case_id):
   existing = get_case(case_id)
   if existing:
       st.session_state.active_case = case_id
       st.session_state.case = prepare_case016_demo_record(existing) if str(case_id).upper() == "CASE-016" else existing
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
   bmi_height = safe_float(measurements.get("BMI calculation height (cm)")) or height
   weight = safe_float(measurements.get("Weight (kg)"))
   waist = safe_float(measurements.get("Waist circumference (cm)"))
   result = dict(measurements)
   if bmi_height and weight and bmi_height > 0:
       result["BMI (kg/m²)"] = round(weight / ((bmi_height / 100) ** 2), 2)
   else:
       result["BMI (kg/m²)"] = None
   if height and waist and height > 0 and waist > 0:
       result["Waist-to-height ratio"] = round(waist / height, 3)
   else:
       result["Waist-to-height ratio"] = None
   return result


WHO_BMI_0_5_URL = "https://raw.githubusercontent.com/abusuraihsakhri/bmi-zscore-who-calculator/master/data/who_bmi_0_5.tsv"
WHO_BMI_5_19_URL = "https://raw.githubusercontent.com/abusuraihsakhri/bmi-zscore-who-calculator/master/data/who_bmi_5_19.tsv"


@st.cache_data(show_spinner=False)
def load_who_bmi_reference_tables():
   """Load mirrored WHO 2006 and WHO 2007 LMS reference tables."""
   under5 = pd.read_csv(WHO_BMI_0_5_URL, sep="\t")
   school_age = pd.read_csv(WHO_BMI_5_19_URL, sep="\t")
   if not {"sex", "age", "l", "m", "s", "loh"}.issubset(under5.columns):
       raise ValueError("WHO 2006 reference table format is incomplete.")
   if not {"sex", "age", "l", "m", "s"}.issubset(school_age.columns):
       raise ValueError("WHO 2007 reference table format is incomplete.")
   if under5.empty or school_age.empty:
       raise ValueError("WHO reference tables are empty.")
   return under5, school_age


def _who_measure_at_z(z, L, M, S):
   if abs(L) < 1e-12:
       return M * math.exp(S * z)
   base = 1.0 + L * S * z
   if base <= 0:
       raise ValueError("Invalid WHO LMS reference parameters.")
   return M * (base ** (1.0 / L))


def _who_adjusted_lms_z(bmi, L, M, S):
   if bmi <= 0 or M <= 0 or S <= 0:
       raise ValueError("BMI and WHO LMS parameters must be positive.")
   if abs(L) < 1e-12:
       z = math.log(bmi / M) / S
   else:
       z = ((bmi / M) ** L - 1.0) / (L * S)
   if z > 3:
       sd3 = _who_measure_at_z(3, L, M, S)
       sd2 = _who_measure_at_z(2, L, M, S)
       return 3.0 + (bmi - sd3) / (sd3 - sd2)
   if z < -3:
       sdneg3 = _who_measure_at_z(-3, L, M, S)
       sdneg2 = _who_measure_at_z(-2, L, M, S)
       return -3.0 + (bmi - sdneg3) / (sdneg2 - sdneg3)
   return z


def calculate_who_bmi_for_age(bmi, age_months, sex, under5_table, school_age_table, age_days=None):
   """Calculate WHO BMI-for-age z-score using sex- and age-specific LMS values."""
   sex_code = 1 if str(sex).strip().lower() == "male" else 2 if str(sex).strip().lower() == "female" else None
   if sex_code is None:
       raise ValueError("Select male or female so the correct WHO reference can be used.")
   age_months = float(age_months)
   if age_months < 60:
       exact_age_days = int(age_days) if age_days not in (None, 0) else int(math.floor(age_months * (365.25 / 12.0) + 0.5))
       if exact_age_days < 0 or exact_age_days > 1826:
           raise ValueError("For children under five, exact age in days must be between 0 and 1826.")
       row = under5_table[(under5_table["sex"] == sex_code) & (under5_table["age"] == exact_age_days)]
       if row.empty:
           raise ValueError("Selected age is outside the WHO 2006 BMI-for-age table.")
       ref = row.iloc[0]
       L, M, S = float(ref["l"]), float(ref["m"]), float(ref["s"])
       standard = "WHO Child Growth Standards 2006 (birth to <5 years)"
       reference_age = f"{exact_age_days} days" + (" (exact age entered)" if age_days not in (None, 0) else " (estimated from completed months)")
       measurement_mode = "Length" if str(ref.get("loh", "")).upper() == "L" else "Height"
   else:
       if age_months >= 229:
           raise ValueError("WHO 2007 BMI-for-age reference ends before 229 completed months.")
       low = int(math.floor(age_months))
       high = int(math.ceil(age_months))
       rows = school_age_table[school_age_table["sex"] == sex_code].set_index("age")
       if low not in rows.index or high not in rows.index:
           raise ValueError("Selected age is outside the WHO 2007 BMI-for-age table.")
       lo, hi = rows.loc[low], rows.loc[high]
       frac = age_months - low
       L = float(lo["l"] + frac * (hi["l"] - lo["l"]))
       M = float(lo["m"] + frac * (hi["m"] - lo["m"]))
       S = float(lo["s"] + frac * (hi["s"] - lo["s"]))
       standard = "WHO Growth Reference 2007 (5–19 years)"
       reference_age = f"{age_months:.1f} completed months"
       measurement_mode = "Standing height"
   z = _who_adjusted_lms_z(float(bmi), L, M, S)
   percentile = max(0.01, min(99.99, 0.5 * (1.0 + math.erf(z / math.sqrt(2.0))) * 100.0))
   if age_months < 60:
       if z > 3: category = "Obesity"
       elif z > 2: category = "Overweight"
       elif z > 1: category = "At risk of overweight"
       elif z < -3: category = "Very low BMI-for-age"
       elif z < -2: category = "Low BMI-for-age"
       else: category = "Within reference range"
   else:
       if z > 2: category = "Obesity"
       elif z > 1: category = "Overweight"
       elif z < -3: category = "Severe thinness"
       elif z < -2: category = "Thinness"
       else: category = "Within reference range"
   return {"z": round(z, 3), "percentile": round(percentile, 2), "category": category,
           "standard": standard, "reference_age": reference_age, "measurement_mode": measurement_mode,
           "L": round(L, 5), "M": round(M, 5), "S": round(S, 5)}


def completeness(case):

   answers = case.get("questionnaire", {})

   total = len(answers)

   completed = sum(

       1 for value in answers.values()

       if str(value.get("answer", "")).strip()

   )

   return completed, total

 

 


def case_lifestyle_profile(case):
    """Show item completeness by questionnaire domain; this is not a risk score."""
    answers = case.get("questionnaire", {})
    domains = [
        ("Child and respondent details", "A"),
        ("Household and family history", "B"),
        ("Health and medical history", "C"),
        ("Diet and eating patterns", "D"),
        ("Physical activity", "E"),
        ("Sedentary behaviour and screens", "F"),
        ("Sleep", "G"),
        ("Wellbeing and social experience", "H"),
        ("Home, school and access", "I"),
    ]
    rows=[]
    for label, prefix in domains:
        items=[v for k,v in answers.items() if str(k).startswith(prefix)]
        done=sum(1 for v in items if str(v.get("answer", "")).strip())
        rows.append({"Domain":label,"Completed":done,"Items":len(items),"Completion":f"{(100*done/len(items)):.0f}%" if items else "—"})
    return pd.DataFrame(rows)


def case_review_prompts(case):
    """Return response-linked prompts for human review; never a diagnostic classifier."""
    answers=case.get("questionnaire", {})
    prompts=[]
    # The app's predefined clinical linkage catalogue is the authoritative list.
    for qid, info in CLINICAL_LINKAGE.items():
        answer=str(answers.get(qid, {}).get("answer", "")).strip()
        if not answer:
            continue
        low=answer.lower()
        negative=(low.startswith("no") or "not reported" in low or "never" in low or "none" in low)
        # Keep sensitive and symptom questions visible for review even when the answer is uncertain.
        positive_terms=("yes", "often", "sometimes", "reported", "limited", "difficult", "barrier", "not consistently", "to be confirmed", "verify", "unknown", "not known", "avoid")
        if not negative and any(term in low for term in positive_terms):
            prompts.append({"Item":qid,"Topic":info[0],"Reported response":answer,"Review note":info[1]})
    return prompts


def beyond_bmi_safety_net(case):
    """Build transparent review prompts across anthropometry, context and safety. This is deliberately not a score, risk category, diagnosis or automated disposition. """
    answers = case.get("questionnaire", {})
    measurements = case.get("measurements", {})

    # 1) Anthropometric signal: display the saved reference result, or request verification.
    z = measurements.get("WHO BMI-for-age z-score")
    category = measurements.get("WHO BMI-for-age category")
    if isinstance(z, (int, float)) and measurements.get("WHO z-score automatically calculated"):
        anthropometry = [
            f"WHO BMI-for-age: {z:+.2f} SD ({category or 'category not recorded'}).",
            "Review measurement technique, age/sex reference selection and the child's serial growth trajectory; a single result is not a diagnosis."
        ]
    else:
        anthropometry = [
            "No verified WHO BMI-for-age result is saved.",
            "Confirm age, sex for the selected reference, length/height and weight before interpreting growth. For under-five children, assess the full WHO Child Growth Standards pathway, including weight-for-length/height as appropriate."
        ]

    # 2) Lifestyle/family context: show only explicit answers that merit discussion.
    context = []
    def answer(qid):
        return str(answers.get(qid, {}).get("answer", "")).strip()
    def affirmative(value):
        low = value.lower()
        return low == "yes" or low.startswith("yes,") or low.startswith("yes ")

    for qid, label in [("B3", "Family history of obesity"), ("B4", "Family history of type 2 diabetes")]:
        value = answer(qid)
        if affirmative(value):
            context.append(f"{label}: {value}")
    for qid, label, terms in [
        ("D5", "Sugar-sweetened beverages", ("3–4 days", "3-4 days", "5–7 days", "5-7 days", "daily", "most days")),
        ("E1", "Physical activity", ("0–1 days", "0-1 days", "2–3 days", "2-3 days", "0 days", "1 day", "2 days", "3 days")),
        ("F1", "School-day recreational screen time", ("2–4 hours", "2-4 hours", "more than 4 hours", "4+ hours")),
    ]:
        value = answer(qid)
        if value and any(term in value.lower() for term in terms):
            context.append(f"{label}: {value}")
    if not context:
        context.append("No predefined lifestyle/family discussion prompts were identified from the available answers. Review the full context; missing answers are not negative findings.")

    # 3) Clinical/safeguarding signals: use the existing response-linked catalogue.
    clinical = case_review_prompts(case)
    clinical_lines = [f"{item['Item']} · {item['Topic']}: {item['Reported response']}" for item in clinical]
    if not clinical_lines:
        clinical_lines = ["No predefined response-linked clinical prompt was detected. This does not rule out symptoms, safeguarding concerns or clinician concern."]

    return {"Anthropometric signal": anthropometry,
            "Lifestyle and family context": context,
            "Clinical safety and wellbeing": clinical_lines}


def render_case_summary(case, compact=False):
    reg=case.get("registration", {})
    consent=case.get("consent", {})
    meas=case.get("measurements", {})
    completed,total=completeness(case)
    review=case.get("doctor_review", {})
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Case ID", case.get("case_id", "—"))
    c2.metric("Age", f"{reg.get('Age (years)', '—')} years")
    c3.metric("Questionnaire", f"{completed}/{total}")
    c4.metric("Clinician review", "Recorded" if review else "Pending")
    st.caption("Respondent: " + str(reg.get("Respondent", "Not recorded")) + " · Sex for growth reference: " + str(reg.get("Sex for growth-reference selection", "Not recorded")))
    st.caption("Consent: " + str(consent.get("Consent status", "Not recorded")) + " · Assent: " + str(consent.get("Assent status", "Not recorded")))
    if meas:
        bmi=meas.get("BMI (kg/m²)")
        st.write("**Measurements snapshot**")
        if isinstance(meas.get("WHO BMI-for-age z-score"), (int, float)) and not meas.get("WHO z-score automatically calculated"):
            st.caption("WHO z-score shown here is transcribed from the supplied case portfolio; it has not been independently recalculated by this app.")
        a,b,c=st.columns(3)
        a.metric("Raw BMI", f"{bmi:.2f} kg/m²" if isinstance(bmi,(int,float)) else "Not recorded")
        a2=meas.get("WHO BMI-for-age z-score")
        b.metric("WHO BMI-for-age z-score", f"{a2:+.2f} SD" if isinstance(a2,(int,float)) else "Not recorded")
        c.metric("BP", (str(meas.get("Systolic BP (mmHg)")) + "/" + str(meas.get("Diastolic BP (mmHg)"))) if meas.get("Systolic BP (mmHg)") and meas.get("Diastolic BP (mmHg)") else "Not recorded")
    else:
        st.caption("No anthropometric measurements have been recorded for this case.")
    prompts=case_review_prompts(case)
    if prompts:
        st.warning(f"{len(prompts)} response-linked review prompt(s) require human review. These are not diagnoses or automated disposition decisions.")
        if not compact:
            st.dataframe(pd.DataFrame(prompts), use_container_width=True, hide_index=True)
    else:
        st.info("No response-linked prompts were detected by the simple display rules. This does not exclude clinical concerns; review the full history and examine the child as appropriate.")
    if not compact:
        if case.get("clinical_context"):
            st.markdown("**Source-provided clinical context (not an app diagnosis or treatment recommendation)**")
            st.json(case.get("clinical_context", {}))
        if case.get("quick_answer_details"):
            st.markdown("**Detailed source quick-questionnaire responses**")
            st.json(case.get("quick_answer_details", {}))
        st.markdown("**Lifestyle / questionnaire domain completeness — not a risk score**")
        st.dataframe(case_lifestyle_profile(case), use_container_width=True, hide_index=True)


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
   "📂 Saved Cases",

   "📝 Questionnaire",

   "📏 Measurements & Results",

   "🌱 METABO-RESET",

   "🩺 Doctor Portal",

   "🤖 AI Assistant",

   "🗂️ Data Manager",

   "📚 About the Research"

]

 

st.sidebar.markdown("## 👶🏻 KID-METABO")

st.sidebar.caption("Pediatric metabolic-health research framework")
st.sidebar.caption("AI explanations support review; they do not make clinical decisions.")

 

if st.session_state.get("nav_redirect") in PAGES:
   st.session_state["navigation_page"] = st.session_state.pop("nav_redirect")

page = st.sidebar.radio("Navigate", PAGES, key="navigation_page")

 

st.sidebar.divider()

st.sidebar.write("**Active case**")

st.sidebar.code(st.session_state.active_case)

 

# Questionnaire completeness is shown only within the relevant case workflow,
# not as a global dashboard or sidebar progress indicator.

 

if st.sidebar.button("Save current case", use_container_width=True):

   save_active()

   st.sidebar.success("Case saved")

 

 

# ============================================================

# 8. HOME

# ============================================================

 

if page == "🏡 Home":

   all_home_cases = get_all_cases()
   saved_count = len(all_home_cases)
   next_id = next_case_id()

   # Portfolio counts are based on the case IDs/data groups preloaded in this prototype.
   synthetic_count = sum(1 for x in all_home_cases if str(x.get("case_id", "")).upper() in {f"CASE-{i:03d}" for i in range(1, 11)})
   mentor_count = sum(1 for x in all_home_cases if str(x.get("case_id", "")).upper() in {f"CASE-{i:03d}" for i in range(11, 16)})
   demo_case_present = any(str(x.get("case_id", "")).upper() == "CASE-016" for x in all_home_cases)

   st.markdown(f""" <div class="hero"> <div class="hero-kicker"><span class="pulse-dot"></span> Pediatric metabolic-health research platform</div> <h1>👶🏻 KID-METABO</h1> <h2>Small steps. Stronger futures.</h2> <p style="font-size:1.08rem;max-width:780px;line-height:1.6;"> A connected digital framework bringing together a child's lifestyle, growth measurements, clinical context and family-centred support. </p> <div class="hero-panel"><b>Welcome to your research workspace.</b><br> <span style="font-size:.9rem;opacity:.92;">A practical workspace for structured pediatric growth and lifestyle review.</span> </div> </div> """, unsafe_allow_html=True)

   st.write("")
   st.subheader("Your case portfolio")
   st.caption("Conference demonstration: every new visitor opening this website starts with the same preloaded CASE-016 record. Their session changes do not overwrite another visitor's view.")
   k1, k2, k3 = st.columns(3)
   k1.metric("Saved case profiles", saved_count)
   k2.metric("Complete demonstration case", "CASE-016" if demo_case_present else "Not loaded")
   k3.metric("Next case ID", next_id)

   st.markdown("#### What is included")
   p1, p2, p3 = st.columns(3)
   p1.metric("Synthetic development profiles", synthetic_count)
   p2.metric("Mentor-provided case profiles", mentor_count)
   p3.metric("Full questionnaire demonstration", "90 items" if demo_case_present else "Not loaded")
   st.info("""**Case library guide** CASE-001–010: synthetic development scenarios. CASE-011–015: mentor-provided pediatric case profiles based on the supplied case portfolio. CASE-016: prepared demonstration record with all 90 questionnaire responses. The five mentor-provided profiles contain the information supplied for each case; they are not represented as having 90 completed answers. Review source records, permissions and research approvals before using case data in research or public demonstrations.""")

   st.markdown("### 🎬 Your presentation-ready case")
   st.markdown("**CASE-016 · Beyond the BMI number** \nA complete 90-item case that lets you demonstrate how growth measurements, family history, daily routines, psychosocial context and clinician review fit together.")
   if st.button("▶ Start the CASE-016 guided demonstration", type="primary", use_container_width=True, key="home_start_case016_demo"):
       if get_case("CASE-016"):
           set_active_case("CASE-016")
           st.session_state["nav_redirect"] = "🎬 CASE-016 Guided Demo"
           st.rerun()
       else:
           st.error("CASE-016 is not available in the case library. Restore the supplied case portfolio first.")

   st.subheader("Continue with KID-METABO")
   quick = st.columns(3)
   with quick[0]:
       st.markdown('<div class="home-card"><div class="icon">🪪</div><h3>Register a case</h3><p>Create a coded case record and document consent status before assessment.</p></div>', unsafe_allow_html=True)
       if st.button("Start case registration", key="home_register", use_container_width=True):
           st.session_state["nav_redirect"] = "🪪 Case Registration"
           st.rerun()
   with quick[1]:
       st.markdown('<div class="home-card"><div class="icon">📂</div><h3>Explore saved cases</h3><p>Open the development profiles and six mentor-provided case records.</p></div>', unsafe_allow_html=True)
       if st.button("Open saved cases", key="home_saved", use_container_width=True):
           st.session_state["nav_redirect"] = "📂 Saved Cases"
           st.rerun()
   with quick[2]:
       st.markdown('<div class="home-card"><div class="icon">📏</div><h3>Review measurements</h3><p>Calculate BMI and automatically interpret it with the correct WHO age- and sex-specific reference.</p></div>', unsafe_allow_html=True)
       if st.button("Go to measurements", key="home_measure", use_container_width=True):
           st.session_state["nav_redirect"] = "📏 Measurements & Results"
           st.rerun()

   st.divider()
   st.subheader("A connected approach to pediatric metabolic health")
   cols = st.columns(4)
   cards = [
       ("🧩", "Understand", "Explore family, lifestyle and social context."),
       ("📏", "Measure", "Record standardized pediatric anthropometry."),
       ("🔗", "Connect", "Link relevant responses to clinical review."),
       ("🤝", "Support", "Plan family-centred guidance and follow-up.")
   ]
   for col, card in zip(cols, cards):
       with col:
           st.markdown(f'<div class="feature"><h2>{card[0]}</h2><h3>{card[1]}</h3><p>{card[2]}</p></div>', unsafe_allow_html=True)

   st.divider()
   st.subheader("Active case snapshot")
   render_case_summary(st.session_state.case, compact=True)
   st.markdown("**Lifestyle domain completeness**")
   st.dataframe(case_lifestyle_profile(st.session_state.case), use_container_width=True, hide_index=True)
   st.error("CLINICAL OVERRIDE: concerning symptoms, abnormal measurements, rapid growth change, safeguarding concerns or clinician concern require appropriate assessment regardless of questionnaire responses or AI output.")
   st.caption("AI explains structured information; the clinician reviews, interprets and decides.")

   st.info("KID-METABO is a research-development prototype. It organizes information for review; it does not diagnose or replace pediatric clinical assessment.")

# 9. WORKING ALGORITHM

# ============================================================

 

elif page == "🎬 CASE-016 Guided Demo":
   # A presentation-friendly walkthrough using the saved CASE-016 record.
   demo = get_case("CASE-016")
   if not demo:
       st.error("CASE-016 is not available. Restore the supplied case portfolio before starting the demonstration.")
   else:
       set_active_case("CASE-016")
       reg = demo.get("registration", {})
       meas = demo.get("measurements", {})
       ctx = demo.get("clinical_context", {})
       q = demo.get("questionnaire", {})
       def demo_answer(qid):
           item = q.get(qid, {})
           return item.get("answer", "Not recorded") if isinstance(item, dict) else str(item)

       st.markdown("# 🎬 CASE-016 | Beyond the BMI number")
       st.caption("Guided presentation mode · every new website visitor opens the same preloaded CASE-016 · source-derived case information")
       st.info("Public demonstration mode: CASE-016 is loaded into each visitor's own session. Changes made by one visitor do not overwrite the shared demonstration record for other visitors.")
       st.markdown('<div class="banner"><b>Opening question for the judges</b><br>“Can a child have a BMI-for-age within the reference range and still need a closer look at their metabolic-health context?”</div>', unsafe_allow_html=True)
       st.write("")
       a,b,c = st.columns(3)
       a.metric("Age", f"{reg.get('Age (years)', '—')} y {reg.get('Age (additional months)', '—')} m")
       b.metric("BMI", f"{meas.get('BMI (kg/m²)', '—')} kg/m²")
       c.metric("Source-reported BMI-for-age", f"{meas.get('WHO BMI-for-age z-score', '—')} SD")
       st.info("**Presenter line:** “This is why KID-METABO does not stop at BMI. It connects measurements with the child's family, lifestyle and clinical context, while leaving decisions to the clinician.”")

       t1,t2,t3,t4,t5 = st.tabs(["1 · The clinical puzzle", "2 · Look beyond BMI", "3 · The daily-life pattern", "4 · Clinician safety review", "5 · METABO-RESET plan"])
       with t1:
           st.subheader("Start with the apparent reassurance")
           st.write("The source portfolio describes an 11-year-4-month-old boy. His recorded BMI is 18.4 kg/m² and the portfolio reports a WHO BMI-for-age z-score of +0.4 SD, within the reference range.")
           st.markdown("**Then reveal the question:** does a reference-range BMI explain every other finding in this case?")
           st.write("**Presenter line:** “If we looked only at BMI, we might miss the reason this family and clinician wanted a more complete review.”")
           st.caption("The z-score is transcribed from the supplied case portfolio; it was not recalculated by this app for this record.")
       with t2:
           st.subheader("Measurements and reported clinical context")
           x1,x2,x3 = st.columns(3)
           x1.metric("Height", f"{meas.get('Height (cm)', '—')} cm")
           x2.metric("Weight", f"{meas.get('Weight (kg)', '—')} kg")
           x3.metric("Waist-to-height ratio", str(meas.get('Waist-to-height ratio', '—')))
           st.markdown("**Source-reported findings**")
           st.write(ctx.get("Reported anthropometric / clinical findings", "Not supplied."))
           st.write(ctx.get("Reported laboratory findings", "Not supplied."))
           st.warning("These measurements and laboratory values require clinician interpretation using appropriate pediatric methods and references. KID-METABO does not diagnose insulin resistance or metabolic syndrome.")
           st.write("**Presenter line:** “The framework makes the additional context visible for review; it does not convert these findings into an automated diagnosis.”")
       with t3:
           st.subheader("The pattern emerges from the questionnaire")
           left,right = st.columns(2)
           with left:
               st.markdown("**Food and activity**")
               st.write(f"Sweetened drinks: {demo_answer('D5')}")
               st.write(f"Fruit: {demo_answer('D3')}")
               st.write(f"Vegetables: {demo_answer('D4')}")
               st.write(f"Activity: {demo_answer('E1')}")
               st.write(f"Activity barriers: {demo_answer('E8')}")
           with right:
               st.markdown("**Sleep, screens and wellbeing**")
               st.write(f"Recreational screen time (school day): {demo_answer('F1')}")
               st.write(f"Sleep duration: {demo_answer('G3')}")
               st.write(f"Activity comfort / peer context: {demo_answer('H1')}")
               st.write(f"Family's first proposed change: {demo_answer('I6')}")
           st.write("**Presenter line:** “The questionnaire helps explain what may be shaping the child's routines: time pressure, screen habits, sleep, food environment and confidence with activity—not simply a lack of motivation.”")
       with t4:
           st.subheader("Beyond-BMI Safety Net · clinician review")
           st.markdown("**1. Anthropometric signal**")
           st.write(f"BMI-for-age: {meas.get('WHO BMI-for-age category', 'Source category not recorded')}. Growth change: {demo_answer('C4')}")
           st.markdown("**2. Lifestyle and family context**")
           st.write(f"Family history: type 2 diabetes — {demo_answer('B4')}; hypertension — {demo_answer('B5')}; lipid disorder — {demo_answer('B6')}; premature cardiovascular disease — {demo_answer('B7')}")
           st.markdown("**3. Clinical safety and wellbeing**")
           st.write(f"Reported health context: {demo_answer('C10')}")
           st.write(f"Psychosocial context: {demo_answer('H2')}")
           st.error("Clinical override remains essential. A clinician must verify the history, measurements and laboratory results, assess symptoms and decide whether further evaluation or referral is needed.")
           st.write("**Presenter line:** “The safety net is a structured checklist for clinician attention—not a score, diagnosis or automated disposition.”")
       with t5:
           st.subheader("Turn assessment into one achievable family goal")
           st.markdown("**Family priority from the source record**")
           st.write(ctx.get("Family priority", "Not supplied."))
           st.markdown("**First small change reported by the family**")
           st.write(demo_answer('I6'))
           st.markdown("**Follow-up preference**")
           st.write(ctx.get("Source-reported follow-up preference", "Not supplied."))
           st.markdown("**Presenter line:** “KID-METABO closes the loop: it helps translate review into a small family-selected behaviour goal and a follow-up conversation through METABO-RESET.”")
           st.success("Demonstration takeaway: KID-METABO links structured lifestyle assessment, pediatric growth interpretation, clinical context, clinician review and family-centred next steps.")
       st.divider()
       st.caption("CASE-016 is a de-identified case record supplied in the project portfolio. Confirm provenance, permissions, ethics approval and consent/assent status before research use. Source-reported values are not independent app validation.")
       if st.button("Open the full 90-item questionnaire for CASE-016", key="demo_open_questionnaire", use_container_width=True):
           st.session_state["nav_redirect"] = "📝 Questionnaire"
           st.rerun()

elif page == "🧭 Working Algorithm":

 

   st.title("🧭 KID-METABO — Working Algorithm")

 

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

        "Calculate BMI and WHO BMI-for-age z-score automatically from age, sex, height and weight."),

       ("7. Clinical care linkage",

        "Connect reported responses with possible clinical relevance and appropriate review."),

       ("8. Clinician review",

        "A qualified clinician reviews the information and determines disposition."),

       ("9. Family guidance",

        "Provide non-stigmatising, practical, family-centred education."),

       ("10. Follow-up",

        "Record clinician-directed follow-up and review history.")

   ]

 

   st.subheader("Workflow at a glance")
   st.markdown("<div style='padding:16px;border:1px solid #8a9aa9;border-radius:12px;text-align:center;font-weight:600;line-height:2'>CONSENT & ELIGIBILITY → QUESTIONNAIRE → STANDARDIZED MEASUREMENTS<br>↓<br>DATA QUALITY → CLINICIAN REVIEW → APPROPRIATE CARE PATHWAY<br>↓<br>FAMILY-CENTRED PLAN → FOLLOW-UP → EVALUATION</div>", unsafe_allow_html=True)
   st.error("CLINICAL OVERRIDE: symptoms, abnormal measurements, rapid growth change, safeguarding concerns or clinician concern take priority over questionnaire patterns and automated summaries.")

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
   st.caption(f"Current workspace: {st.session_state.active_case} · next available ID: {next_case_id()}")
   if st.button(f"Start a new case ({next_case_id()})", key="new_case_from_registration"):
       cid = next_case_id()
       set_active_case(cid)
       st.rerun()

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

 

       age_col1, age_col2 = st.columns(2)
       with age_col1:
           age = st.number_input(
               "Child age (completed years)",
               min_value=0, max_value=17,
               value=int(registration.get("Age (years)", 5))
           )
       with age_col2:
           age_months = st.number_input(
               "Additional completed months (0–11)",
               min_value=0, max_value=11,
               value=int(registration.get("Age (additional months)", 0)),
               help="Record completed months; this age is used for automatic WHO BMI-for-age z-score calculation in Measurements & Results."
           )

 

       sex_options = ["Female","Male","Not recorded / requires review"]
       current_sex = registration.get("Sex for growth-reference selection", "Female")
       sex = st.selectbox(
           "Sex variable for selected growth reference",
           sex_options,
           index=sex_options.index(current_sex) if current_sex in sex_options else 0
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
               "Age (additional months)": int(age_months),
               "Age (completed months)": int(age) * 12 + int(age_months),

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

 

elif page == "📂 Saved Cases":

   st.title("📂 Saved Cases")
   st.caption("Case library · mapped questionnaire responses · clinician-review workspace")
   all_cases = sorted(get_all_cases(), key=lambda x: x.get("case_id", ""))
   development_cases = [x for x in all_cases if x.get("data_status") == "Development case profile"]
   c1, c2, c3 = st.columns(3)
   c1.metric("Saved case profiles", len(all_cases))
   c2.metric("Included development profiles", len(development_cases))
   c3.metric("Next case ID", next_case_id())
   st.info("Open any case to review its supplied questionnaire responses, measurements and clinical context. CASE-016 contains the complete 90-item demonstration instrument. New case IDs continue from CASE-017.")
   search = st.text_input("Search case ID or scenario", key="saved_case_search")
   filtered = [x for x in all_cases if search.lower() in (str(x.get("case_id", "")) + " " + str(x.get("scenario_title", "")) + " " + str(x.get("scenario_descriptor", ""))).lower()]
   if filtered:
       for record in filtered:
           cid = record.get("case_id", "")
           reg = record.get("registration", {})
           completed, total = completeness(record)
           with st.expander(f"{cid} · {record.get('scenario_title', 'Case profile')}"):
               a,b,c = st.columns(3)
               a.write(f"**Age:** {reg.get('Age (years)', 'Not recorded')} years")
               b.write(f"**Sex:** {reg.get('Sex for growth-reference selection', 'Not recorded')}")
               c.write(f"**Questionnaire:** {completed}/{total}")
               st.write(record.get("scenario_descriptor", ""))
               st.caption(record.get("data_status", "Case profile"))
               if record.get("clinical_context"):
                   st.markdown("**Source-provided clinical context**")
                   st.json(record.get("clinical_context", {}))
               if record.get("quick_answer_details"):
                   st.markdown("**Detailed quick-questionnaire responses**")
                   st.json(record.get("quick_answer_details", {}))
               if record.get("measurements"):
                   st.write("**Recorded measurement fields:**")
                   st.json(record.get("measurements", {}))
               if record.get("doctor_review"):
                   st.write("**Saved clinician review:**")
                   st.json(record.get("doctor_review", {}))
               rows = [{"Item":qid,"Question":v.get("question", ""),"Response":v.get("answer", "")} for qid,v in record.get("questionnaire", {}).items()]
               st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True, height=300)
               left,right = st.columns(2)
               with left:
                   if st.button(f"Open {cid} in workspace", key=f"open_{cid}", use_container_width=True):
                       set_active_case(cid)
                       st.rerun()
               with right:
                   st.download_button("Download case JSON", data=case_to_json(record), file_name=f"{cid}.json", mime="application/json", key=f"download_{cid}", use_container_width=True)
               st.warning("Deleting a case permanently removes its saved record and clinician-review history. This cannot be undone.")
               confirm_delete = st.checkbox(f"I confirm that I want to permanently delete {cid}", key=f"confirm_delete_{cid}")
               if st.button(f"Delete {cid}", key=f"delete_{cid}", disabled=not confirm_delete, use_container_width=True):
                   delete_case_record(cid)
                   if st.session_state.active_case == cid:
                       replacement_id = next_case_id()
                       set_active_case(replacement_id)
                       save_active()
                   st.success(f"{cid} was deleted.")
                   st.rerun()
   else:
       st.warning("No cases match your search.")
   st.divider()
   st.subheader("Create the next case")
   st.write(f"Next available identifier: **{next_case_id()}**")
   if st.button(f"Create and open {next_case_id()}", type="primary", use_container_width=True):
       cid = next_case_id()
       set_active_case(cid)
       save_active()
       st.rerun()


elif page == "📝 Questionnaire":

   st.title("📝 Quick Lifestyle Questionnaire")
   st.caption("A short demonstration version: 8 simple questions, designed to complete in about 1–2 minutes.")
   st.write(f"Active case: `{st.session_state.active_case}`")
   st.info("This quick version is for demonstration and structured conversation. It is not a diagnostic test and does not generate a risk score.")

   quick_questions = [
       ("D3", "How many portions of fruit does the child usually eat each day?", ["Choose an answer", "None", "0–1 portion", "1 portion", "2 portions", "3 or more portions"]),
       ("D4", "How many portions of vegetables does the child usually eat each day?", ["Choose an answer", "None", "0–1 portion", "1 portion", "2 portions", "3 or more portions"]),
       ("D5", "On how many days per week does the child drink sweetened beverages?", ["Choose an answer", "Never", "1–2 days", "3–4 days", "5–7 days"]),
       ("E1", "On how many days per week is the child active for at least 60 minutes?", ["Choose an answer", "None", "1 day", "1–2 days", "2–3 days", "3–4 days", "4–5 days", "6–7 days"]),
       ("F1", "How much recreational screen time does the child usually have on a school day?", ["Choose an answer", "Less than 1 hour", "1–2 hours", "2–4 hours", "More than 4 hours"]),
       ("G3", "Approximately how many hours does the child sleep on a school night?", ["Choose an answer", "Less than 7 hours", "7–8 hours", "8–9 hours", "9–10 hours", "More than 10 hours", "Not sure"]),
       ("C6", "Does the child often feel unusually thirsty or urinate more often than usual?", ["Choose an answer", "No", "Yes", "Not sure"]),
       ("H5", "Does the family feel able to make one small healthy-routine change together?", ["Choose an answer", "Yes", "Maybe, with support", "Not at the moment"]),
   ]
   for qid, question, options in quick_questions:
       current = str(st.session_state.case.get("quick_answers", {}).get(qid, answer_value(qid) or ""))
       idx = options.index(current) if current in options else 0
       selected = st.selectbox(question, options, index=idx, key=f"quick_{qid}")
       st.session_state.case.setdefault("quick_answers", {})[qid] = "" if selected == options[0] else selected

   priority = st.text_input("What is the family's main health priority? (optional)", value=str(st.session_state.case.get("quick_questionnaire_priority", "")), placeholder="e.g. healthier snacks, more active play, better sleep")
   st.session_state.case["quick_questionnaire_priority"] = priority
   if st.button("Save quick questionnaire", type="primary", use_container_width=True):
       st.session_state.case["questionnaire_demo_version"] = "8-item quick demonstration questionnaire"
       save_active()
       st.success("Quick questionnaire saved to this case.")

   answered = sum(1 for qid, _, _ in quick_questions if str(st.session_state.case.get("quick_answers", {}).get(qid, answer_value(qid)) or "").strip())
   if st.session_state.case.get("quick_answer_details"):
       with st.expander("View detailed source responses for this case"):
           st.json(st.session_state.case.get("quick_answer_details", {}))
   st.progress(answered / len(quick_questions))
   st.caption(f"Completed: {answered} of {len(quick_questions)} quick questions")

   with st.expander("Research questionnaire — full 90-item version (not needed for the 5-minute demonstration)"):
       st.caption("The full research instrument is retained for research development, expert review and future piloting. CASE-016 is preloaded with all 90 responses transcribed from the supplied portfolio; review and verify each response before research use.")
       for section, items in FULL_QUESTIONNAIRE.items():
           st.markdown(f"**{section} · {len(items)} items**")
           for qid, question in items:
               current = answer_value(qid)
               value = st.text_area(f"{qid}. {question}", value=str(current), key=f"full_answer_{qid}", height=65)
               update_answer(qid, question, section, value)
       if st.button("Save full research questionnaire", key="save_full_questionnaire"):
           save_active()
           st.success("Full questionnaire responses saved.")


elif page == "📏 Measurements & Results":

   st.title("📏 Measurements & Results")
   st.caption("Enter the child's age, sex and standardized measurements. KID-METABO calculates BMI and WHO BMI-for-age z-score automatically.")
   m = st.session_state.case.get("measurements", {})
   reg = st.session_state.case.get("registration", {})
   default_age_value = m.get("Age (years)", reg.get("Age (years)", 5.0))
   default_age = float(5.0 if default_age_value is None else default_age_value)
   default_age = max(0.0, min(17.0, default_age))
   default_years = int(default_age)
   default_months = int(m.get("Age (completed months)", reg.get("Age (additional months)", round((default_age - default_years) * 12))) or 0) % 12
   if default_months == 12:
       default_years += 1
       default_months = 0
   st.info("**Automatic calculation:** raw BMI is calculated first. The app selects WHO 2006 for children under 5 or WHO 2007 for ages 5–19, using age and sex to retrieve the correct LMS reference values.")

   with st.form("measurements_form"):
       st.subheader("1. Child details")
       c1, c2, c3 = st.columns(3)
       with c1:
           age_years = st.number_input("Completed age (years)", min_value=0, max_value=17, value=min(default_years, 17), step=1)
       with c2:
           age_months = st.number_input("Additional completed months", min_value=0, max_value=11, value=default_months, step=1, help="Exact completed months are used for the WHO reference lookup.")
       with c3:
           sex_options = ["Female", "Male", "Not recorded / requires review"]
           current_sex = m.get("Sex for reference", reg.get("Sex for growth-reference selection", "Female"))
           sex = st.selectbox("Sex for WHO reference", sex_options, index=sex_options.index(current_sex) if current_sex in sex_options else 0)
       total_months = int(age_years) * 12 + int(age_months)
       age_decimal = total_months / 12
       exact_age_days = st.number_input("Exact age in days (optional; improves under-five calculation)", min_value=0, max_value=1826, value=int(m.get("Age (days for WHO reference)", 0) or 0), step=1, help="For children under 5, enter exact age in days if known. Leave 0 to let the app estimate the nearest day from completed months. This field is ignored from age 5 onward.")
       st.subheader("2. Measurements")
       a, b = st.columns(2)
       with a:
           height = st.number_input("Length / height (cm)", min_value=0.0, max_value=220.0, value=float(m.get("Height (cm)", 0.0) or 0.0), step=0.1, help="Use recumbent length below 2 years and standing height from 2 years, following the measurement protocol.")
           weight = st.number_input("Weight (kg)", min_value=0.0, max_value=200.0, value=float(m.get("Weight (kg)", 0.0) or 0.0), step=0.1)
           waist = st.number_input("Waist circumference (cm; optional)", min_value=0.0, max_value=200.0, value=float(m.get("Waist circumference (cm)", 0.0) or 0.0), step=0.1)
       with b:
           default_method = "Recumbent length" if total_months < 24 else "Standing height"
           method_options = ["Recumbent length", "Standing height"]
           saved_method = m.get("Measurement method", default_method)
           method = st.selectbox("How was length / height measured?", method_options, index=method_options.index(saved_method) if saved_method in method_options else method_options.index(default_method))
           sbp = st.number_input("Systolic BP (mmHg; optional)", min_value=0, max_value=250, value=int(m.get("Systolic BP (mmHg)", 0) or 0))
           dbp = st.number_input("Diastolic BP (mmHg; optional)", min_value=0, max_value=160, value=int(m.get("Diastolic BP (mmHg)", 0) or 0))
           measurement_date = st.date_input("Measurement date", value=date.today())
       entered_by = st.selectbox("Entered by", ["Healthcare professional", "Research staff", "Other"])
       measurement_notes = st.text_input("Measurement notes (optional)", value=str(m.get("Measurement method / notes", "")))
       save_measurement = st.form_submit_button("Calculate BMI + WHO z-score and save", use_container_width=True, type="primary")

   if save_measurement:
       if height <= 0 or weight <= 0:
           st.error("Enter a valid positive length/height and weight before calculating.")
       elif sex == "Not recorded / requires review":
           st.error("Select the child's sex for the WHO reference. The app will not guess or assign a reference.")
       else:
           bmi_height = float(height)
           conversion_note = "No length/height conversion applied."
           if total_months < 24 and method == "Standing height":
               bmi_height = height + 0.7
               conversion_note = "WHO conversion applied: +0.7 cm to standing height for a child under 24 months."
           elif total_months >= 24 and method == "Recumbent length":
               bmi_height = height - 0.7
               conversion_note = "WHO conversion applied: −0.7 cm to recumbent length for a child aged 24 months or older."
           if bmi_height <= 0:
               st.error("The converted length/height is invalid. Check the measurement.")
           else:
               raw_bmi = weight / ((bmi_height / 100) ** 2)
               try:
                   under5_table, school_age_table = load_who_bmi_reference_tables()
                   who = calculate_who_bmi_for_age(raw_bmi, total_months, sex, under5_table, school_age_table, exact_age_days)
                   measurements = {
                       "Age (years)": round(age_decimal, 4), "Age (completed months)": total_months,
                       "Sex for reference": sex, "Height (cm)": height, "Weight (kg)": weight,
                       "Measurement method": method, "BMI calculation height (cm)": round(bmi_height, 2),
                       "Age (days for WHO reference)": exact_age_days if total_months < 60 and exact_age_days > 0 else None,
                       "Length/height conversion": conversion_note,
                       "Waist circumference (cm)": waist if waist > 0 else None,
                       "Systolic BP (mmHg)": sbp if sbp > 0 else None,
                       "Diastolic BP (mmHg)": dbp if dbp > 0 else None,
                       "Measurement date": str(measurement_date), "Entered by": entered_by,
                       "Measurement method / notes": measurement_notes,
                       "WHO BMI-for-age z-score": who["z"], "WHO BMI-for-age percentile": who["percentile"],
                       "WHO BMI-for-age category": who["category"], "WHO reference standard": who["standard"],
                       "WHO reference age": who["reference_age"],
                       "WHO reference LMS": {"L": who["L"], "M": who["M"], "S": who["S"]},
                       "WHO z-score automatically calculated": True,
                       "Age pathway": "Under 5: WHO Child Growth Standards 2006" if total_months < 60 else "5–17 years: WHO Growth Reference 2007"
                   }
                   st.session_state.case["measurements"] = calculate_measurements(measurements)
                   save_active()
                   st.success("BMI and WHO BMI-for-age z-score calculated automatically and saved.")
                   st.rerun()
               except Exception as exc:
                   st.error(f"The WHO reference calculation could not be completed: {exc}")
                   st.caption("Check the internet connection and the child's age, sex and measurements. No z-score has been guessed or manually substituted.")

   m = st.session_state.case.get("measurements", {})
   st.divider()
   st.subheader("3. Results and source measurements")
   bmi = m.get("BMI (kg/m²)")
   z = m.get("WHO BMI-for-age z-score")
   percentile = m.get("WHO BMI-for-age percentile")
   category = m.get("WHO BMI-for-age category")
   if isinstance(bmi, (int, float)):
       # Use two-column rows so long labels and values remain readable on
       # laptop, tablet and mobile layouts (four narrow metric cards clipped text).
       result_left, result_right = st.columns(2)
       with result_left:
           st.metric("Raw BMI", f"{bmi:.2f} kg/m²")
       with result_right:
           st.metric("Approximate BMI-for-age percentile", f"{percentile:.1f}th" if isinstance(percentile, (int, float)) else "Not available")

       st.markdown("### BMI-for-age z-score")
       if isinstance(z, (int, float)):
           st.markdown(
               f"""<div style="background:linear-gradient(110deg,#eaf6ff,#f4f0ff);border:1px solid #cbdff2;border-radius:16px;padding:20px 22px;margin:8px 0 14px 0;"> <div style="font-size:14px;font-weight:700;color:#36536d;">WHO BMI-FOR-AGE Z-SCORE</div> <div style="font-size:clamp(34px,5vw,48px);font-weight:900;line-height:1.2;color:#17324d;margin:4px 0;">{z:+.2f} SD</div> <div style="font-size:16px;color:#28445d;">{category or 'WHO category requires review'}</div> </div>""",
               unsafe_allow_html=True
           )
           if m.get("WHO z-score automatically calculated"):
               st.caption("The z-score was calculated by this prototype from the selected WHO age- and sex-specific LMS reference. It is not a diagnosis by itself and requires verification before clinical use.")
           else:
               st.caption("This z-score was transcribed from the supplied case portfolio and has not been recalculated by this app. Verify the age, sex, measurements and WHO reference before clinical interpretation.")
       else:
           st.warning("A WHO BMI-for-age z-score has not been calculated for this saved measurement record.")

       if category:
           st.info(f"**WHO interpretation:** {category}. Interpret this result alongside the child's growth trajectory, clinical findings and relevant history.")

       with st.expander("View complete calculated results and reference details", expanded=True):
           result_rows = [
               ("Raw BMI", f"{bmi:.2f} kg/m²"),
               ("WHO BMI-for-age z-score", f"{z:+.2f} SD" if isinstance(z, (int, float)) else "Not calculated"),
               ("Approximate percentile", f"{percentile:.1f}th percentile" if isinstance(percentile, (int, float)) else "Not available"),
               ("WHO BMI-for-age interpretation", category or "Not available"),
               ("Z-score provenance", "Calculated by this prototype" if m.get("WHO z-score automatically calculated") else m.get("WHO z-score source", "Not recorded")),
               ("Age used for reference", f"{m.get('Age (completed months)', '—')} completed months"),
               ("Sex used for reference", m.get("Sex for reference", "—")),
               ("Height / length entered", f"{m.get('Height (cm)', '—')} cm"),
               ("Weight entered", f"{m.get('Weight (kg)', '—')} kg"),
               ("WHO reference standard", m.get("WHO reference standard", "—")),
               ("WHO reference age", str(m.get("WHO reference age", "—"))),
               ("Measurement date", str(m.get("Measurement date", "—"))),
               ("Measurement method", m.get("Measurement method", "—")),
           ]
           lms_detail = m.get("WHO reference LMS", {}) or {}
           if lms_detail:
               result_rows.extend([
                   ("WHO LMS – L (skewness)", str(lms_detail.get("L", "—"))),
                   ("WHO LMS – M (reference median)", str(lms_detail.get("M", "—"))),
                   ("WHO LMS – S (coefficient of variation)", str(lms_detail.get("S", "—"))),
               ])
           result_rows.append(("Length/height conversion", m.get("Length/height conversion", "No conversion information saved.")))
           st.table(pd.DataFrame(result_rows, columns=["Calculated result", "Recorded value"]))
           st.caption("Percentile is an approximation derived from the calculated z-score. WHO reference selection is age- and sex-specific. The displayed category is a growth-reference interpretation, not a diagnosis.")
   else:
       st.info("No calculated results to display yet. Enter the child's age, sex, height and weight above, then select **Calculate BMI + WHO z-score and save**.")

   with st.expander("What is a BMI-for-age z-score, how is it calculated, and why is it important?", expanded=True):
       st.markdown("A **z-score** expresses how far a child's measurement is above or below the reference median, in standard-deviation units. A value of 0 is near the reference median; +2 is two SD above it; −2 is two SD below it.")
       st.latex(r"z = \frac{(BMI/M)^L - 1}{L \times S}")
       st.markdown("**L, M and S** are the WHO age- and sex-specific reference parameters: L adjusts for skewness, M is the median BMI, and S is the coefficient of variation. When L is effectively zero, the logarithmic form is used. WHO's adjusted method is applied beyond ±3 SD.")
       st.markdown("**Why it matters:** children's BMI changes naturally with age and differs by sex during growth. A raw BMI number or adult BMI cut-off cannot correctly classify a child. The z-score places the child's BMI in the context of the appropriate pediatric growth standard and supports consistent growth review over time.")
       st.markdown("**What the app does:** it calculates BMI, selects the correct WHO reference (2006 for birth to under 5 years; 2007 for ages 5–19), looks up/interpolates the LMS values, calculates the z-score and percentile, and displays the corresponding age-specific interpretation. It does not diagnose a disease.")
       st.caption("For under-five children, enter exact age in days when known. If it is left at 0, the app estimates the nearest day from completed months. Exact date of birth and measurement date are preferable for clinical precision.")

   if isinstance(z, (int, float)):
       if m.get("Age (completed months)", 0) < 60:
           st.markdown("**WHO 2006 interpretation for under-five children:** >+1 SD = at risk of overweight; >+2 SD = overweight; >+3 SD = obesity. Values below −2 SD require clinical assessment for low BMI-for-age; below −3 SD is very low. Weight-for-length/height and the child's full growth pattern should also be reviewed clinically.")
       else:
           st.markdown("**WHO 2007 interpretation for ages 5–19:** >+1 SD = overweight; >+2 SD = obesity; <−2 SD = thinness; <−3 SD = severe thinness.")

   st.caption("Blood pressure is recorded for clinician review only; this prototype does not automatically interpret pediatric BP percentiles. Waist-to-height ratio is descriptive and is not used as a stand-alone pediatric diagnosis.")
   if m and isinstance(z, (int, float)):
       st.divider()
       st.subheader("AI explanation of these results")
       st.caption("Open the AI Assistant with this case's saved measurements ready for a parent-friendly or clinician-oriented explanation.")
       if st.button("🤖 Get AI summary in AI Assistant", key="measurement_ai_summary", type="primary", use_container_width=True):
           st.session_state["ai_source_mode"] = "Measurements & Results"
           st.session_state["ai_audience_mode"] = "Parent / caregiver explanation"
           st.session_state["ai_auto_generate"] = True
           st.session_state["nav_redirect"] = "🤖 AI Assistant"
           st.rerun()

   if m:
       st.subheader("Saved measurement record")
       st.json(m)
   st.subheader("Data completeness")
   completed, total = completeness(st.session_state.case)
   st.write(f"Questionnaire: {completed}/{total} items completed")
   st.write("Measurements: " + ("Recorded" if m else "Not recorded"))
   st.download_button("Download current case report (JSON)", data=case_to_json(st.session_state.case), file_name=f"{st.session_state.active_case}_report.json", mime="application/json")

elif page == "🌱 METABO-RESET":

   st.title("🌱 METABO-RESET")
   st.subheader("Family-centred 12-week healthy-routine planner")
   st.write("METABO-RESET translates the assessment conversation into small, practical goals agreed with the child and family.")
   st.info("Proposed family-centred framework for this research prototype — not a validated treatment programme. Goals should be age-appropriate, non-stigmatising and adapted by the treating clinician. Avoid restrictive diets or weight-shaming.")

   case = st.session_state.case
   saved_plan = case.get("metabo_reset", {})
   st.markdown("### 1. Set up the family's plan")
   with st.form("metabo_reset_setup"):
       start_date = st.date_input("Plan start date", value=date.fromisoformat(saved_plan.get("start_date", str(date.today()))) if saved_plan.get("start_date") else date.today())
       main_goal = st.selectbox("Main family priority", ["Build balanced everyday meals", "Increase enjoyable movement", "Improve sleep routine", "Create healthier screen habits", "Build a balanced routine across all areas"], index=["Build balanced everyday meals", "Increase enjoyable movement", "Improve sleep routine", "Create healthier screen habits", "Build a balanced routine across all areas"].index(saved_plan.get("main_goal", "Build a balanced routine across all areas")) if saved_plan.get("main_goal") in ["Build balanced everyday meals", "Increase enjoyable movement", "Improve sleep routine", "Create healthier screen habits", "Build a balanced routine across all areas"] else 4)
       c1, c2 = st.columns(2)
       with c1:
           nutrition_goal = st.selectbox("Nutrition goal", ["Add fruit or vegetables to a daily meal", "Choose water more often", "Establish regular family meals", "Reduce frequent sugary drinks", "Other / discuss with clinician"], index=["Add fruit or vegetables to a daily meal", "Choose water more often", "Establish regular family meals", "Reduce frequent sugary drinks", "Other / discuss with clinician"].index(saved_plan.get("nutrition_goal", "Add fruit or vegetables to a daily meal")) if saved_plan.get("nutrition_goal") in ["Add fruit or vegetables to a daily meal", "Choose water more often", "Establish regular family meals", "Reduce frequent sugary drinks", "Other / discuss with clinician"] else 0)
           activity_goal = st.selectbox("Movement goal", ["Daily active play or walking", "Try a sport or activity the child enjoys", "Take regular movement breaks", "Plan active family time", "Adapt movement to the child's abilities"], index=["Daily active play or walking", "Try a sport or activity the child enjoys", "Take regular movement breaks", "Plan active family time", "Adapt movement to the child's abilities"].index(saved_plan.get("activity_goal", "Daily active play or walking")) if saved_plan.get("activity_goal") in ["Daily active play or walking", "Try a sport or activity the child enjoys", "Take regular movement breaks", "Plan active family time", "Adapt movement to the child's abilities"] else 0)
       with c2:
           sleep_goal = st.selectbox("Sleep goal", ["Keep a consistent bedtime routine", "Create a calm screen-free wind-down", "Review sleep duration and quality", "Discuss snoring or sleep concerns with a clinician"], index=["Keep a consistent bedtime routine", "Create a calm screen-free wind-down", "Review sleep duration and quality", "Discuss snoring or sleep concerns with a clinician"].index(saved_plan.get("sleep_goal", "Keep a consistent bedtime routine")) if saved_plan.get("sleep_goal") in ["Keep a consistent bedtime routine", "Create a calm screen-free wind-down", "Review sleep duration and quality", "Discuss snoring or sleep concerns with a clinician"] else 0)
           screen_goal = st.selectbox("Screen-time goal", ["Screen-free family meals", "Agree on a family recreational screen routine", "Add movement breaks during long sitting", "Keep devices away during bedtime routine"], index=["Screen-free family meals", "Agree on a family recreational screen routine", "Add movement breaks during long sitting", "Keep devices away during bedtime routine"].index(saved_plan.get("screen_goal", "Screen-free family meals")) if saved_plan.get("screen_goal") in ["Screen-free family meals", "Agree on a family recreational screen routine", "Add movement breaks during long sitting", "Keep devices away during bedtime routine"] else 0)
       support = st.selectbox("Family support approach", ["Weekly family check-in", "Simple daily tick-list", "Clinician / healthcare-worker follow-up", "School or community support", "Combination of these"], index=["Weekly family check-in", "Simple daily tick-list", "Clinician / healthcare-worker follow-up", "School or community support", "Combination of these"].index(saved_plan.get("support", "Weekly family check-in")) if saved_plan.get("support") in ["Weekly family check-in", "Simple daily tick-list", "Clinician / healthcare-worker follow-up", "School or community support", "Combination of these"] else 0)
       family_note = st.text_area("One small change the family chooses (optional)", value=str(saved_plan.get("family_note", "")), placeholder="Write the family's own achievable first step.")
       st.markdown("**One measurable family-selected behaviour goal**")
       family_goal = st.text_input("What will the family try?", value=str(saved_plan.get("family_goal", "")), placeholder="e.g. Take a 15-minute family walk after dinner")
       goal_baseline = st.text_input("Current routine / baseline", value=str(saved_plan.get("goal_baseline", "")), placeholder="e.g. Usually 1 day per week")
       goal_target = st.text_input("Agreed first target", value=str(saved_plan.get("goal_target", "")), placeholder="e.g. Try this on 3 days per week")
       saved_review_date = date.today()
       try:
           if saved_plan.get("goal_review_date"):
               saved_review_date = date.fromisoformat(str(saved_plan["goal_review_date"]))
       except Exception:
           pass
       goal_review_date = st.date_input("Date to review this goal", value=saved_review_date)
       plan_submitted = st.form_submit_button("Save METABO-RESET plan", type="primary", use_container_width=True)

   if plan_submitted:
       case["metabo_reset"] = {"start_date": str(start_date), "main_goal": main_goal, "nutrition_goal": nutrition_goal, "activity_goal": activity_goal, "sleep_goal": sleep_goal, "screen_goal": screen_goal, "support": support, "family_note": family_note, "family_goal": family_goal, "goal_baseline": goal_baseline, "goal_target": goal_target, "goal_review_date": str(goal_review_date), "goal_progress_status": saved_plan.get("goal_progress_status", "Not started"), "goal_progress_note": saved_plan.get("goal_progress_note", ""), "status": "Plan created"}
       save_active()
       st.success("METABO-RESET plan saved for this case.")
       saved_plan = case["metabo_reset"]

   if saved_plan:
       st.divider()
       if saved_plan.get("demo_draft"):
           st.info("**Preloaded CASE-016 demonstration draft:** based on the family's recorded priority and questionnaire response. This is not a signed-off care plan; clinician and family confirmation remain pending.")
       st.markdown("### 2. Your family's 12-week plan")
       st.caption(f"Start date: {saved_plan.get('start_date', '—')} · Status: {saved_plan.get('status', 'Plan created')}")
       st.markdown(f"**Main priority:** {saved_plan.get('main_goal', '—')}")
       phases = [
           ("Weeks 1–2 · Start gently", "Discuss the family's priorities, understand current routines and agree on one achievable change."),
           ("Weeks 3–4 · Nutrition", saved_plan.get("nutrition_goal", "Build a balanced meal routine") + ". Focus on regular meals, water and accessible nutritious foods."),
           ("Weeks 5–6 · Movement", saved_plan.get("activity_goal", "Enjoyable movement") + ". Choose safe, enjoyable activity suited to the child's age and abilities."),
           ("Weeks 7–8 · Sleep and screens", saved_plan.get("sleep_goal", "Consistent sleep routine") + "; " + saved_plan.get("screen_goal", "Healthy screen habits") + "."),
           ("Weeks 9–10 · Combine habits", "Continue the selected nutrition, movement, sleep and screen goals; identify barriers and adjust together."),
           ("Weeks 11–12 · Review and maintain", "Review what worked, celebrate effort, agree on sustainable next steps and arrange clinical follow-up when appropriate.")
       ]
       for heading, detail in phases:
           with st.expander(heading, expanded=False):
               st.write(detail)
       if saved_plan.get("family_note"):
           st.info("Family-chosen first step: " + saved_plan["family_note"])
       st.write("**Support approach:** " + saved_plan.get("support", "—"))
       if saved_plan.get("family_goal"):
           st.markdown("### Family goal tracker")
           st.write(f"**Agreed behaviour:** {saved_plan.get('family_goal')}")
           st.write(f"**Baseline:** {saved_plan.get('goal_baseline') or 'Not recorded'} · **First target:** {saved_plan.get('goal_target') or 'Not recorded'}")
           st.write(f"**Review date:** {saved_plan.get('goal_review_date', '—')} · **Progress:** {saved_plan.get('goal_progress_status', 'Not started')}")

       st.markdown("### 3. Weekly interactive check-in")
       progress = saved_plan.get("weekly_checkins", {})
       week_labels = [f"Week {i}" for i in range(1, 13)]
       selected_weeks = st.multiselect("Mark the weeks completed", week_labels, default=[w for w in week_labels if progress.get(w, {}).get("completed", False)], key=f"reset_weeks_{st.session_state.active_case}")
       checkin_note = st.text_area("Progress, successes or barriers to discuss", value=str(saved_plan.get("checkin_note", "")), key=f"reset_note_{st.session_state.active_case}", placeholder="e.g. Family enjoyed evening walks; bedtime remains difficult.")
       goal_status_options = ["Not started", "Trying the goal", "Making progress", "Goal achieved", "Needs adjustment / support"]
       previous_goal_status = saved_plan.get("goal_progress_status", "Not started")
       goal_status = st.selectbox("Progress on the agreed behaviour goal", goal_status_options, index=goal_status_options.index(previous_goal_status) if previous_goal_status in goal_status_options else 0, key=f"reset_goal_status_{st.session_state.active_case}")
       goal_progress_note = st.text_input("Brief goal progress note (optional)", value=str(saved_plan.get("goal_progress_note", "")), key=f"reset_goal_progress_{st.session_state.active_case}", placeholder="What changed? What made it easier or harder?")
       if st.button("Save weekly progress", use_container_width=True):
           saved_plan["weekly_checkins"] = {w: {"completed": w in selected_weeks} for w in week_labels}
           saved_plan["checkin_note"] = checkin_note
           saved_plan["goal_progress_status"] = goal_status
           saved_plan["goal_progress_note"] = goal_progress_note
           saved_plan["status"] = f"{len(selected_weeks)} of 12 weeks checked"
           case["metabo_reset"] = saved_plan
           save_active()
           st.success("METABO-RESET progress saved.")
           st.rerun()
       st.progress(len([w for w in week_labels if progress.get(w, {}).get("completed", False)]) / 12)
       st.caption(f"{sum(1 for w in week_labels if progress.get(w, {}).get('completed', False))} of 12 weeks marked complete")
   else:
       st.caption("Create a plan above to generate the 12-week schedule and activate progress tracking.")

   st.divider()
   st.markdown("### Clinical safety and follow-up")
   st.warning("METABO-RESET does not replace clinical assessment. Concerning symptoms, abnormal findings, rapid growth changes, psychosocial distress or clinician concerns require appropriate clinical review regardless of progress in this plan.")
   st.caption("This 12-week outline is a proposed demonstration framework; it is not equivalent to a validated or intensive evidence-based treatment programme. Individualise goals and follow-up with the child's clinician.")


elif page == "🩺 Doctor Portal":

   st.title("🩺 Doctor Portal")
   st.caption("A simple demonstration view: review the key information, record a decision, and save follow-up.")
   case = st.session_state.case
   reg = case.get("registration", {})
   meas = case.get("measurements", {})
   completed, total = completeness(case)
   bmi = meas.get("BMI (kg/m²)")
   zscore = meas.get("WHO BMI-for-age z-score")
   category = meas.get("WHO BMI-for-age category")

   st.subheader(f"Current case · {st.session_state.active_case}")
   top = st.columns(4)
   age_years_display = reg.get("Age (years)", meas.get("Age (years)", "—"))
   age_months_display = reg.get("Age (additional months)", None)
   age_label = f"{age_years_display}y {age_months_display}m" if age_months_display is not None else f"{age_years_display} years"
   top[0].metric("Age", age_label)
   top[1].metric("Sex", str(reg.get("Sex for growth-reference selection", meas.get("Sex for reference", "—"))))
   top[2].metric("Questionnaire", f"{completed}/{total}")
   top[3].metric("Raw BMI", f"{bmi:.2f}" if isinstance(bmi, (int, float)) else "Not recorded")
   if isinstance(zscore, (int, float)) and meas.get("WHO z-score automatically calculated"):
       st.success(f"WHO BMI-for-age z-score: **{zscore:.2f} SD** · {category or 'Review category'}")
   elif isinstance(zscore, (int, float)):
       st.info(f"Source-reported WHO BMI-for-age z-score: **{zscore:.2f} SD** · verify source measurements and reference before interpretation. This value was not calculated by the app.")
   else:
       st.info("No WHO BMI-for-age z-score is saved yet. Open Measurements & Results to enter age, sex, height and weight for automatic calculation.")
   st.error("Clinical override: symptoms, abnormal findings, rapid growth change or clinician concern take priority over the questionnaire or automated output.")

   st.subheader("Beyond-BMI Safety Net · structured clinician review")
   st.caption("Three transparent review domains bring together growth measurements, lifestyle/family context and clinical safety. These are prompts for discussion—not a validated risk score, diagnosis or automated care decision.")
   safety_domains = beyond_bmi_safety_net(case)
   safety_cols = st.columns(3)
   for col, (domain, items) in zip(safety_cols, safety_domains.items()):
       with col:
           st.markdown(f"**{domain}**")
           for item in items:
               st.write("• " + item)

   with st.expander("View the key case information", expanded=False):
       left, right = st.columns(2)
       with left:
           st.markdown("**Registration**")
           st.write({k: v for k, v in reg.items() if v not in (None, "", [])})
           st.markdown("**Measurements**")
           st.write({k: v for k, v in meas.items() if v not in (None, "", [])})
       with right:
           st.markdown("**Questionnaire overview**")
           st.dataframe(case_lifestyle_profile(case), use_container_width=True, hide_index=True)
           st.markdown("**Consent status**")
           st.write(case.get("consent", {}))

   st.divider()
   st.subheader("Record a clinical review")
   previous = case.get("doctor_review", {})
   with st.form("doctor_review_form_simple"):
       clinician = st.text_input("Clinician name / identifier", value=str(previous.get("clinician", "")))
       disposition_options = ["Not yet reviewed", "Routine follow-up", "Further clinical assessment recommended", "Urgent assessment advised", "No further action documented"]
       previous_disposition = previous.get("disposition", "Not yet reviewed")
       disposition = st.selectbox("Clinical decision", disposition_options, index=disposition_options.index(previous_disposition) if previous_disposition in disposition_options else 0)
       assessment = st.text_area("Brief clinical notes / plan", value=str(previous.get("assessment", previous.get("plan", ""))), height=100)
       followup_default = date.today()
       try:
           if previous.get("followup_date"):
               followup_default = date.fromisoformat(str(previous["followup_date"]))
       except Exception:
           pass
       followup = st.date_input("Follow-up date", value=followup_default)
       submitted = st.form_submit_button("Save clinical review", type="primary", use_container_width=True)
   if submitted:
       review = {"review_date": str(date.today()), "clinician": clinician, "role": "Clinician / reviewer", "disposition": disposition,
                 "assessment": assessment, "plan": assessment, "followup_date": str(followup)}
       if st.session_state.active_case == "CASE-016":
           st.session_state.case["doctor_review"] = review
           st.session_state["case016_session_changes"] = True
           st.info("This demonstration review is stored only in your current session; it is not added to the shared case record.")
       else:
           save_review(st.session_state.active_case, review)
           st.session_state.case["doctor_review"] = review
           save_active()
           st.success("Clinical review saved.")

   st.divider()
   st.subheader("Previous reviews")
   history = get_reviews(st.session_state.active_case)
   if history.empty:
       st.caption("No previous review has been saved for this case.")
   else:
       st.dataframe(history[["Review date", "Clinician", "Disposition", "Follow-up date"]], use_container_width=True, hide_index=True)
   st.caption("AI explains structured information; the clinician independently reviews and decides. This portal is a demonstration and documentation aid, not an automated diagnostic system.")


# ============================================================

# 15. THREE-LAYER AI ASSISTANT



# ============================================================

 

elif page == "🤖 AI Assistant":

 

   st.title("🤖 AI Assistant")

 

   st.write("Case-specific explanations using structured questionnaire responses and recorded measurements.")
   st.info("AI explains structured information; clinician decides. AI cannot diagnose, prescribe, recalculate WHO z-scores, or override clinical assessment. WHO z-scores are calculated deterministically in Measurements & Results.")

 

   source_mode_options = [
       "Questionnaire explanation",
       "Measurements & Results",
       "Custom question"
   ]
   if st.session_state.get("ai_source_mode") not in source_mode_options:
       st.session_state["ai_source_mode"] = "Questionnaire explanation"
   if st.session_state.get("ai_audience_mode") not in [
       "Parent / caregiver explanation", "Clinician-oriented summary"
   ]:
       st.session_state["ai_audience_mode"] = "Parent / caregiver explanation"

   source_mode = st.radio(
       "What should the AI explain?", source_mode_options,
       horizontal=True, key="ai_source_mode"
   )
   audience = st.radio(
       "Who is this explanation for?",
       ["Parent / caregiver explanation", "Clinician-oriented summary"],
       horizontal=True, key="ai_audience_mode"
   )

   current_case = st.session_state.case
   if source_mode == "Questionnaire explanation":
       st.caption("The AI will use the child's questionnaire responses and relevant registration details.")
       request_default = (
           "Explain the questionnaire findings in clear language. Summarise the reported "
           "lifestyle, family and psychosocial context; identify unanswered or unclear items; "
           "and suggest practical, non-judgmental topics the family and clinician may discuss."
       )
       structured_data = {
           "case_id": current_case.get("case_id"),
           "registration": current_case.get("registration", {}),
           "consent": current_case.get("consent", {}),
           "questionnaire": current_case.get("questionnaire", {})
       }
   elif source_mode == "Measurements & Results":
       st.caption("The AI will use the saved anthropometry and automatically calculated WHO growth-reference results.")
       request_default = (
           "Explain the recorded height, weight, raw BMI, WHO BMI-for-age z-score, percentile "
           "and interpretation. Explain what the z-score means, what it does and does not show, "
           "and list appropriate points for clinician review. Do not independently diagnose."
       )
       structured_data = {
           "case_id": current_case.get("case_id"),
           "registration": current_case.get("registration", {}),
           "measurements": current_case.get("measurements", {})
       }
   else:
       st.caption("Ask a question about the current case. The assistant can use both questionnaire and measurement information.")
       request_default = "Answer my question using the structured case information. Clearly separate recorded facts from general explanation."
       structured_data = current_case

   request = st.text_area(
       "What would you like the assistant to explain or answer?",
       value=request_default, key="ai_user_request", height=110
   )

   def make_prompt():
       safety = """ You are an educational explanation assistant for KID-METABO. Mandatory safeguards: - Do not diagnose any child. - Do not classify pediatric obesity or metabolic syndrome as a medical diagnosis. - Do not create a risk score or apply adult BMI cut-offs. - Use only the WHO BMI-for-age z-score already calculated and saved in the case record; never invent, estimate or manually alter a missing value. - Do not independently interpret pediatric blood pressure. - Do not prescribe medicines, supplements or restrictive diets. - Do not invent missing data or imply unanswered questions are negative findings. - Distinguish recorded facts, general educational information and points requiring clinical review. - State clearly: AI explains; clinician decides. Never issue a diagnosis, treatment decision or referral decision. - Suggest clinician review where appropriate. - Use respectful, non-stigmatising and age-appropriate language. - Protect confidentiality. Do not claim this research prototype is clinically validated. """
       if audience.startswith("Parent"):
           style = """ Write for a parent or caregiver in plain, reassuring language. Avoid jargon, blame, frightening language and restrictive diet advice. Explain what the recorded information means, what remains uncertain, and what the family may discuss with the child's clinician. Use short headings and practical supportive wording. """
       else:
           style = """ Write a concise clinician-oriented structured summary with headings: 1. Recorded information 2. Interpretation / clinical context 3. Missing or uncertain information 4. Points for clinician review 5. Suggested clarification questions 6. Limitations Do not make a diagnosis or independently determine disposition. """
       if source_mode == "Questionnaire explanation":
           focus = "Focus only on questionnaire and relevant registration data. Do not infer findings from measurements that are not included."
       elif source_mode == "Measurements & Results":
           focus = """Focus on anthropometry and the stored WHO calculation. Explain raw BMI versus BMI-for-age z-score. Explain that WHO LMS uses age- and sex-specific L (skewness), M (median) and S (coefficient of variation) parameters; the app calculates z-score from the selected WHO reference. Explain the clinical value and limitations of a single measurement and the importance of growth trajectory. Do not recalculate or change the stored result. For under-five children, distinguish WHO 2006 standards from WHO 2007 reference for ages 5–19. Do not diagnose from BMI alone."""
       else:
           focus = "Answer the user's custom question using only relevant information in the supplied case record and safe general education."
       return (safety + "\n" + style + "\n" + focus
               + "\nUSER REQUEST:\n" + request
               + "\n\nSTRUCTURED CASE DATA:\n"
               + json.dumps(structured_data, ensure_ascii=False, default=str))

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

 

       case = structured_data

 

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

 

   auto_generate = bool(st.session_state.pop("ai_auto_generate", False))
   if auto_generate or st.button("Generate explanation", use_container_width=True, type="primary"): 

 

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

 

       st.caption("AI provider / fallback layer: " + output["provider"] + " · AI explains; clinician decides.")

 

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

   st.subheader("Deployment persistence check")
   st.warning("The app uses a local SQLite database. On hosted deployments, local storage may be reset during rebuilds or instance replacement. Before presenting, create a case, save it, refresh/reopen it, and download a JSON backup. Keep a copy of the backup outside the app.")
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

 

   st.write(""" **KID-METABO: Development of an Integrated Digital Framework for Pediatric Metabolic-Risk Screening and Personalized Family-Centred Care in Kazakhstan.** """)

 


   st.header("Research problem")

 

   st.write(""" Pediatric metabolic-health assessment requires consideration of growth, family history, lifestyle, sleep, physical activity, psychosocial wellbeing and the social environment. Information is often collected in separate settings. A structured digital framework may help organize these domains and connect family-reported information with appropriate clinician review. """)

 

   st.header("Research aim")

 

   st.write(""" To develop a culturally adaptable digital framework integrating lifestyle questionnaire findings, age-appropriate anthropometric assessment and clinician-led review to support personalized family guidance and appropriate clinical referral. """)

 

   st.header("Digital prototype and current capabilities")

   st.write(""" The KID-METABO web prototype includes coded case registration, the 90-item questionnaire across Sections A–I, 10 fictional development profiles (CASE-001–010), five mentor-provided pediatric case profiles (CASE-011–015) and one complete 90-item demonstration case (CASE-016), a stepwise algorithm, measurements and results, response-linked clinical care prompts, a three-domain Beyond-BMI Safety Net for clinician review, a clinician review and follow-up portal, a METABO-RESET family goal tracker, AI-assisted explanatory summaries, and data import/export and backup tools. The AI layer is designed to explain structured information and support communication. It is not a diagnostic engine and cannot replace clinician assessment, prescribe treatment or override clinical judgement. The current BMI workflow calculates raw BMI and can automatically derive a WHO BMI-for-age z-score from age- and sex-specific LMS reference tables; z-scores transcribed from the supplied case portfolio are explicitly marked as source-reported, not app-calculated. All six case records are de-identified in the public-facing app; consent, assent, ethics approval, provenance and source measurements must be verified before research analysis. The calculation is a research-prototype feature and requires verification before clinical use. """)

   st.header("Specific objectives")

 

   objectives = [

       "Identify relevant family, lifestyle, medical and environmental factors.",

       "Integrate the existing 90-item questionnaire with focused research items.",

       "Develop a structured digital case-registration and response workflow.",

       "Connect questionnaire responses with possible clinical relevance and next steps.",
       "Provide an explainable Beyond-BMI Safety Net across anthropometry, lifestyle/family context and clinical safety prompts.",
       "Link METABO-RESET to one family-selected behaviour goal with a baseline, target, review date and progress check-in.",

       "Integrate transparent anthropometric calculations.",

       "Develop a clinician review, disposition and follow-up portal.",

       "Explore AI-assisted explanation with clinician oversight.",

       "Plan expert review, cognitive testing, usability assessment and future validation."

   ]

 

   for objective in objectives:

       st.markdown("- " + objective)

 

   st.header("Research methodology")

 

   st.write(""" Proposed development stages: 1. Instrument review and mapping. 2. Expert review of questionnaire content. 3. Cognitive interviews and cultural adaptation. 4. Digital prototype development. 5. Feasibility and usability assessment. 6. Data-quality and workflow evaluation. 7. Future validation after ethics approval. """)

 

   st.subheader("Questionnaire and measurement approach")

 

   st.write(""" The application combines the existing 90-item questionnaire (Sections A–I) with the focused PDF-derived question bank. Overlapping questions are mapped to reduce duplicate data entry. The questionnaire is a proposed research instrument and should undergo expert review and cognitive testing before use as a formal research measure. Staff-only measurements should be recorded using standardized procedures. For children under five, the prototype calculates raw BMI and a WHO 2006 BMI-for-age z-score, but this does not replace assessment using the full WHO Child Growth Standards, including weight-for-length or weight-for-height as appropriate. For ages 5–19, raw BMI is calculated and interpreted using the WHO 2007 BMI-for-age reference and age- and sex-specific z-scores. Adult BMI cut-offs are not applied to children. The prototype retrieves WHO 2006 and WHO 2007 LMS reference values and calculates an approximate percentile. Under-five age is approximated from completed months unless exact age in days is entered; exact dates and standardized measurements are preferable for clinical precision. """)

 

   st.header("Data analysis plan")

 

   st.write(""" Initial analysis should describe response distributions, missingness, feasibility, measurement completeness and domain patterns. Do not create arbitrary summed risk scores. For instrument evaluation, consider expert content review, cognitive interviews, test-retest reliability and appropriate agreement statistics. Heterogeneous checklist items should not automatically be treated as one reflective scale. """)

 

   st.header("Ethics and privacy")

 

   st.write(""" Real research involving children requires institutional ethics approval, parent or guardian consent, age-appropriate child assent where applicable, secure data storage and an approved clinical referral pathway. Use coded identifiers and avoid entering direct personal identifiers. Do not upload identifiable child health information to external AI providers. """)

 

   st.markdown("**Automatic WHO calculation:** The app uses the WHO 2006 Child Growth Standards for birth to under five and the WHO 2007 Growth Reference for ages 5–19. It selects LMS parameters by age and sex, calculates the z-score and approximate percentile, and applies WHO's adjusted LMS method beyond ±3 SD. The reference tables are downloaded from a public mirror of WHO-maintained `anthro` / `anthroplus` reference data; only public reference data are downloaded, not child measurements. An internet connection is required for the first calculation on a new app instance.")

   st.header("Limitations")

 

   limitations = [

       "This is a research-stage prototype, not a validated diagnostic tool or medical device.",

       "The questionnaire has not yet been validated.",

       "WHO BMI-for-age z-scores are calculated automatically using age- and sex-specific LMS reference tables; the current prototype uses completed months for age entry and is not a validated medical device.",
       "Under-five raw BMI is not a stand-alone growth-status classification; WHO Child Growth Standards and clinical assessment are required.",

       "No pediatric blood-pressure interpretation is implemented.",

       "No automatic diagnosis or risk score is generated.",

       "AI explanations may be incomplete or incorrect and require clinician oversight.",

       "SQLite storage on Streamlit Community Cloud is not guaranteed to persist across rebuilds.",

       "The system does not replace clinical assessment."

   ]

 

   for item in limitations:

       st.markdown("- " + item)

 

   st.header("Future development")

 

   st.write(""" Future work may include expert-panel review, cognitive testing, Kazakh and Russian adaptation, validated growth-reference integration, security assessment, approved data infrastructure, feasibility testing and prospective clinical validation. """)

 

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

 

   st.info(""" Research-stage prototype. It is not a validated diagnostic tool, medical device or independent clinical decision-maker. """)

 

 

# ============================================================

# 18. GLOBAL SAVE / FOOTER

# ============================================================

 

st.divider()

 

st.caption(

   "KID-METABO • Pediatric metabolic-health research prototype"

   " • Case: " + st.session_state.active_case

)
