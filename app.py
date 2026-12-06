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

from datetime import date, datetime

 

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
    nums = []
    for cid in ids:
        match = re.fullmatch(r"CASE-(\d+)", str(cid))
        if match:
            nums.append(int(match.group(1)))
    return f"CASE-{max(nums, default=0)+1:03d}"


def db():

   conn = sqlite3.connect(DB_PATH, timeout=30)

   conn.execute(""" CREATE TABLE IF NOT EXISTS cases ( case_id TEXT PRIMARY KEY, payload TEXT NOT NULL, updated_at TEXT NOT NULL ) """)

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

 

 

def seed_builtin_cases():
   """Insert the 15 supplied development profiles without overwriting existing records."""
   existing = {x.get("case_id") for x in get_all_cases()}
   added = 0
   for case in builtin_case_series():
       if case.get("case_id") not in existing:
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

   st.session_state.active_case = next_case_id()

 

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
        a,b,c=st.columns(3)
        a.metric("Raw BMI", f"{bmi:.2f} kg/m²" if isinstance(bmi,(int,float)) else "Not recorded")
        a2=meas.get("WHO BMI-for-age z-score")
        b.metric("WHO BMI-for-age z-score", f"{a2:.2f}" if isinstance(a2,(int,float)) and meas.get("WHO z-score verified") else "Not verified")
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

   "🔗 Clinical Care Linkage",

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

   now = datetime.now()
   hour = now.hour
   greeting = "Good morning" if hour < 12 else ("Good afternoon" if hour < 17 else "Good evening")
   all_home_cases = get_all_cases()
   saved_count = len(all_home_cases)
   next_id = next_case_id()
   completed, total = completeness(st.session_state.case)
   completion_pct = int((completed / total) * 100) if total else 0

   st.markdown(f""" <div class="hero"> <div class="hero-kicker"><span class="pulse-dot"></span> Pediatric metabolic-health research platform</div> <h1>👶🏻 KID-METABO</h1> <h2>Small steps. Stronger futures.</h2> <p style="font-size:1.08rem;max-width:780px;line-height:1.6;"> A connected digital framework bringing together a child's lifestyle, growth measurements, clinical context and family-centred support. </p> <div class="hero-panel"><b>{greeting}.</b> Welcome to your research workspace.<br> <span style="font-size:.9rem;opacity:.92;">{now.strftime('%A, %d %B %Y')} · {now.strftime('%H:%M')} local device time</span> </div> </div> """, unsafe_allow_html=True)

   st.write("")
   st.subheader("Your workspace at a glance")
   k1, k2, k3, k4 = st.columns(4)
   k1.metric("Saved case profiles", saved_count)
   k2.metric("Next case ID", next_id)
   k3.metric("Active case", st.session_state.active_case)
   k4.metric("Questionnaire completed", f"{completion_pct}%")

   st.progress(completion_pct / 100 if total else 0)
   st.caption(f"Active case questionnaire: {completed} of {total} items completed")

   st.subheader("Continue with KID-METABO")
   quick = st.columns(3)
   with quick[0]:
       st.markdown('<div class="home-card"><div class="icon">🪪</div><h3>Register a case</h3><p>Create a coded case record and document consent status before assessment.</p></div>', unsafe_allow_html=True)
       if st.button("Start case registration", key="home_register", use_container_width=True):
           st.session_state["nav_redirect"] = "🪪 Case Registration"
           st.rerun()
   with quick[1]:
       st.markdown('<div class="home-card"><div class="icon">📂</div><h3>Explore saved cases</h3><p>Open the 15 development profiles and continue a structured case review.</p></div>', unsafe_allow_html=True)
       if st.button("Open saved cases", key="home_saved", use_container_width=True):
           st.session_state["nav_redirect"] = "📂 Saved Cases"
           st.rerun()
   with quick[2]:
       st.markdown('<div class="home-card"><div class="icon">📏</div><h3>Review measurements</h3><p>Calculate raw BMI and follow the appropriate age-based pediatric pathway.</p></div>', unsafe_allow_html=True)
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
               min_value=5, max_value=17,
               value=int(registration.get("Age (years)", 5))
           )
       with age_col2:
           age_months = st.number_input(
               "Additional completed months (0–11)",
               min_value=0, max_value=11,
               value=int(registration.get("Age (additional months)", 0)),
               help="Record exact age in completed months for growth-reference lookup. The WHO z-score is still calculated externally."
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
   st.info("Open any case to review its complete mapped questionnaire, measurements (where supplied), and clinician-review workspace. New case IDs continue from CASE-016.")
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
               st.caption("Scenario profile · questionnaire responses mapped from the supplied case-series document")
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
   st.caption("Enter standardized measurements. The calculation pathway changes according to the child's age.")

   m = st.session_state.case.get("measurements", {})
   reg = st.session_state.case.get("registration", {})
   default_age = float(m.get("Age (years)", reg.get("Age (years)", 5.0)) or 5.0)
   default_age = max(0.0, min(17.0, default_age))
   default_years = int(default_age)
   default_months = int(round((default_age - default_years) * 12))
   if default_months == 12:
       default_years += 1
       default_months = 0

   with st.form("measurements_form"):
       st.subheader("1. Child details")
       c1, c2, c3 = st.columns(3)
       with c1:
           age_years = st.number_input("Completed age (years)", min_value=0, max_value=17, value=min(default_years, 17), step=1)
       with c2:
           age_months = st.number_input("Additional completed months", min_value=0, max_value=11, value=default_months, step=1, help="Enter completed months to establish exact age.")
       with c3:
           sex_options = ["Female", "Male", "Not recorded / requires review"]
           current_sex = m.get("Sex for reference", reg.get("Sex for growth-reference selection", "Female"))
           sex = st.selectbox("Sex for growth reference", sex_options, index=sex_options.index(current_sex) if current_sex in sex_options else 0)

       total_months = int(age_years) * 12 + int(age_months)
       age_decimal = total_months / 12
       if total_months < 60:
           st.info("**Age pathway: under 5 years.** This section calculates raw BMI only. Raw BMI is not used here to assign a pediatric weight-status category. For clinical growth assessment, use WHO Child Growth Standards, including weight-for-length/height as appropriate.")
       elif total_months < 216:
           st.success("**Age pathway: 5 years and older.** Calculate raw BMI, then interpret BMI-for-age using the WHO 2007 age- and sex-specific reference (the reference covers ages 5–19, including the 5–9-year group). A raw BMI number alone does not determine the category.")
       else:
           st.warning("This focused measurement interface supports ages 0–17 years. For ages 5–17, use the WHO 2007 BMI-for-age reference (published for ages 5–19); do not apply adult BMI cut-offs.")

       st.subheader("2. Measurements")
       a, b = st.columns(2)
       with a:
           height = st.number_input("Length / height (cm)", min_value=0.0, max_value=220.0, value=float(m.get("Height (cm)", 0.0) or 0.0), step=0.1, help="Use recumbent length where appropriate for young children and standing height when age/protocol requires it.")
           weight = st.number_input("Weight (kg)", min_value=0.0, max_value=200.0, value=float(m.get("Weight (kg)", 0.0) or 0.0), step=0.1)
           waist = st.number_input("Waist circumference (cm; optional)", min_value=0.0, max_value=200.0, value=float(m.get("Waist circumference (cm)", 0.0) or 0.0), step=0.1)
       with b:
           sbp = st.number_input("Systolic BP (mmHg; optional)", min_value=0, max_value=250, value=int(m.get("Systolic BP (mmHg)", 0) or 0))
           dbp = st.number_input("Diastolic BP (mmHg; optional)", min_value=0, max_value=160, value=int(m.get("Diastolic BP (mmHg)", 0) or 0))
           measurement_date = st.date_input("Measurement date", value=date.today())
           entered_by = st.selectbox("Entered by", ["Healthcare professional", "Research staff", "Other"])
       measurement_method = st.text_input("Measurement method / notes", value=str(m.get("Measurement method / notes", "")))

       who_bmi_z = None
       who_z_recorded = False
       if 60 <= total_months < 216:
           st.subheader("3. WHO BMI-for-age (5–17 years)")
           who_bmi_z = st.number_input("WHO BMI-for-age z-score (SD)", min_value=-5.0, max_value=5.0, value=float(m.get("WHO BMI-for-age z-score", 0.0) or 0.0), step=0.1, format="%.2f", help="Enter only a z-score obtained from the correct WHO 2007 sex-specific reference using exact age in completed months and BMI.")
           who_z_recorded = st.checkbox("I verified this z-score against the correct WHO age- and sex-specific reference", value=bool(m.get("WHO z-score verified", False)))

       submit_label = "Calculate raw BMI" if total_months < 60 else "Calculate BMI and save measurements"
       save_measurement = st.form_submit_button(submit_label, use_container_width=True, type="primary")

   if save_measurement:
       if height <= 0 or weight <= 0:
           st.error("Enter a valid positive length/height and weight before calculating BMI.")
       elif total_months >= 216:
           st.error("This focused interface covers ages 0–17 years. Use an appropriate growth reference for older adolescents; never apply adult BMI cut-offs to children.")
       elif total_months >= 60 and not who_z_recorded:
           st.error("For ages 5–17, enter a WHO BMI-for-age z-score and confirm that it was verified. Raw BMI alone cannot classify pediatric weight status.")
       else:
           measurements = {
               "Age (years)": round(age_decimal, 4),
               "Age (completed months)": total_months,
               "Sex for reference": sex,
               "Height (cm)": height,
               "Weight (kg)": weight,
               "Waist circumference (cm)": waist if waist > 0 else None,
               "Systolic BP (mmHg)": sbp if sbp > 0 else None,
               "Diastolic BP (mmHg)": dbp if dbp > 0 else None,
               "Measurement date": str(measurement_date),
               "Entered by": entered_by,
               "Measurement method / notes": measurement_method,
               "WHO BMI-for-age z-score": who_bmi_z if (total_months >= 60 and who_z_recorded) else None,
               "WHO z-score verified": bool(who_z_recorded) if total_months >= 60 else False,
               "Age pathway": "Under 5: raw BMI only" if total_months < 60 else "5–17 years: WHO BMI-for-age"
           }
           st.session_state.case["measurements"] = calculate_measurements(measurements)
           save_active()
           st.success("Raw BMI calculated and measurements saved." if total_months < 60 else "BMI calculated and measurements saved.")
           st.rerun()

   m = st.session_state.case.get("measurements", {})
   st.divider()
   st.subheader("Calculated results")
   bmi = m.get("BMI (kg/m²)")
   whtr = m.get("Waist-to-height ratio")
   r1, r2, r3 = st.columns(3)
   r1.metric("Raw BMI", f"{bmi:.2f} kg/m²" if isinstance(bmi, (int, float)) else "Not calculated")
   r2.metric("Waist-to-height ratio", f"{whtr:.3f}" if isinstance(whtr, (int, float)) else "Not available")
   r3.metric("Age at measurement", f"{m.get('Age (completed months)', '—')} months" if m.get("Age (completed months)") is not None else "Not recorded")

   with st.expander("How is raw BMI calculated?", expanded=True):
       st.latex(r"\mathrm{BMI} = \frac{\mathrm{Weight\ (kg)}}{\mathrm{Height\ (m)}^2}")
       st.markdown("**Example:** If weight is 20 kg and height is 110 cm (1.10 m):")
       st.latex(r"\mathrm{BMI} = \frac{20}{1.10^2} = 16.53\;\mathrm{kg/m^2}")
       st.caption("Height in centimetres is divided by 100 before squaring. The BMI formula produces a raw numerical value; it does not by itself classify a child's growth status.")

   age_saved_months = m.get("Age (completed months)")
   if age_saved_months is not None and age_saved_months < 60:
       st.info("**Under-five result:** Raw BMI is shown for calculation transparency only. Do not interpret it using adult BMI categories or use it alone to classify the child. For WHO growth assessment under five, use the appropriate Child Growth Standards (for example, weight-for-length/height) and clinical context.")
   elif age_saved_months is not None and 60 <= age_saved_months < 120:
       st.subheader("WHO BMI-for-age interpretation · ages 5–17 years (WHO 2007 reference: 5–19 years)")
       st.caption("WHO 2007 Growth Reference. Categories are determined by BMI-for-age z-score (SD), not fixed raw BMI values. The z-score must use sex and exact age in completed months.")
       who_rows = [
           {"WHO category": "Severe thinness", "BMI-for-age z-score": "< −3 SD"},
           {"WHO category": "Thinness", "BMI-for-age z-score": "≥ −3 to < −2 SD"},
           {"WHO category": "No thinness / no overweight threshold crossed", "BMI-for-age z-score": "≥ −2 to ≤ +1 SD"},
           {"WHO category": "Overweight", "BMI-for-age z-score": "> +1 to ≤ +2 SD"},
           {"WHO category": "Obesity", "BMI-for-age z-score": "> +2 SD"}
       ]
       st.dataframe(pd.DataFrame(who_rows), use_container_width=True, hide_index=True)
       z = m.get("WHO BMI-for-age z-score")
       if z is not None and m.get("WHO z-score verified"):
           if z < -3: category = "Severe thinness"
           elif z < -2: category = "Thinness"
           elif z > 2: category = "Obesity"
           elif z > 1: category = "Overweight"
           else: category = "No thinness / no overweight threshold crossed"
           st.success(f"Recorded WHO BMI-for-age category: **{category}** (z-score {z:.2f} SD)")
       else:
           st.warning("No verified WHO z-score is recorded. The application will not infer a category from raw BMI.")
   else:
       st.info("Enter and save a child's age and measurements to display the appropriate age-based interpretation guidance.")

   st.caption("Blood pressure is recorded for clinician review only; this prototype does not automatically interpret pediatric BP percentiles. Waist-to-height ratio is descriptive and is not used as a stand-alone pediatric diagnosis.")
   if m:
       st.subheader("Saved measurement record")
       st.json(m)
   st.subheader("Data completeness")
   completed, total = completeness(st.session_state.case)
   st.write(f"Questionnaire: {completed}/{total} items completed")
   st.write("Measurements: " + ("Recorded" if m else "Not recorded"))
   st.download_button("Download current case report (JSON)", data=case_to_json(st.session_state.case), file_name=f"{st.session_state.active_case}_report.json", mime="application/json")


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
   st.error("CLINICAL OVERRIDE: concerning symptoms, abnormal measurements, rapid growth change or safeguarding concerns require clinical assessment even if other questionnaire responses appear reassuring.")
   prompts=case_review_prompts(st.session_state.case)
   st.subheader("Response-linked review prompts")
   if prompts:
       st.dataframe(pd.DataFrame(prompts), use_container_width=True, hide_index=True)
   else:
       st.info("No response-linked prompts detected by the display rules. Review every answer; absence of a prompt is not a negative clinical screen.")

 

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
   st.caption("AI explains structured information; the clinician independently reviews and decides.")
   render_case_summary(st.session_state.case, compact=False)
   st.error("CLINICAL OVERRIDE: do not allow questionnaire completeness, BMI alone or an AI-generated summary to delay assessment when symptoms, abnormal findings, safeguarding concerns or clinician judgement indicate concern.")

 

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

 

   st.write("Case-specific explanations using structured questionnaire responses and recorded measurements.")
   st.info("AI explains structured information; clinician decides. AI cannot diagnose, calculate WHO z-scores, prescribe, or override clinical assessment.")

 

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

 

       safety = """ You are an educational explanation assistant for KID-METABO. Mandatory safeguards: - Do not diagnose any child. - Do not classify pediatric obesity or metabolic syndrome. - Do not create a risk score. - Do not apply adult BMI cut-offs. - Do not invent BMI-for-age z-scores. - Do not independently interpret pediatric blood pressure. - Do not prescribe medicines, supplements or restrictive diets. - Do not invent missing data. - Structure the answer under: (1) Reported facts, (2) Missing or uncertain information, (3) Neutral clinician-review questions, and (4) Supportive family-friendly explanation. - State clearly that AI explains; clinician decides. Never issue a diagnosis, score, treatment decision or referral decision. - Distinguish reported information from clinical interpretation. - Suggest clinician review where appropriate. - Use respectful, non-stigmatising language. - Protect confidentiality. - Do not claim this research prototype is clinically validated. """

 

       if audience.startswith("Parent"):

           style = """ Explain in plain, supportive language for a parent or caregiver. Avoid frightening or blaming language. Focus on what was reported, what information is missing, and what questions the family may discuss with a clinician. """

       else:

           style = """ Write a concise structured clinical-support summary. Use headings: 1. Reported information 2. Missing information 3. Potential areas for review 4. Neutral clarification questions 5. Limitations Do not make a diagnosis or independent disposition decision. """

 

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

 

   st.info("The first 15 case profiles in the Saved Cases library are fictional development scenarios prepared to demonstrate questionnaire mapping and workflow testing; they are not recruited participants or observed clinical data.")

   st.header("Research problem")

 

   st.write(""" Pediatric metabolic-health assessment requires consideration of growth, family history, lifestyle, sleep, physical activity, psychosocial wellbeing and the social environment. Information is often collected in separate settings. A structured digital framework may help organize these domains and connect family-reported information with appropriate clinician review. """)

 

   st.header("Research aim")

 

   st.write(""" To develop a culturally adaptable digital framework integrating lifestyle questionnaire findings, age-appropriate anthropometric assessment and clinician-led review to support personalized family guidance and appropriate clinical referral. """)

 

   st.header("Digital prototype and current capabilities")

   st.write(""" The KID-METABO web prototype includes coded case registration, the 90-item questionnaire across Sections A–I, a saved-case library containing 15 fictional development profiles, a stepwise algorithm, measurements and results, response-linked clinical care prompts, a clinician review and follow-up portal, AI-assisted explanatory summaries, and data import/export and backup tools. The AI layer is designed to explain structured information and support communication. It is not a diagnostic engine and cannot replace clinician assessment, prescribe treatment or override clinical judgement. The current BMI workflow calculates raw BMI; the 5–17-year WHO classification requires a separately verified age- and sex-specific z-score. """)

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

 

   st.write(""" Proposed development stages: 1. Instrument review and mapping. 2. Expert review of questionnaire content. 3. Cognitive interviews and cultural adaptation. 4. Digital prototype development. 5. Feasibility and usability assessment. 6. Data-quality and workflow evaluation. 7. Future validation after ethics approval. """)

 

   st.subheader("Questionnaire and measurement approach")

 

   st.write(""" The application combines the existing 90-item questionnaire (Sections A–I) with the focused PDF-derived question bank. Overlapping questions are mapped to reduce duplicate data entry. The questionnaire is a proposed research instrument and should undergo expert review and cognitive testing before use as a formal research measure. Staff-only measurements should be recorded using standardized procedures. For children under five, the interface calculates raw BMI for transparency only and directs growth assessment to the WHO Child Growth Standards, including weight-for-length or weight-for-height as appropriate. For ages 5–17, raw BMI is calculated and weight-status interpretation follows WHO 2007 BMI-for-age z-score thresholds using exact age in completed months and sex. The reference includes the 5–9-year group and extends through age 19. Adult BMI cut-offs are not applied to children. The current prototype requires a verified WHO z-score to be entered; it does not calculate z-scores automatically. """)

 

   st.header("Data analysis plan")

 

   st.write(""" Initial analysis should describe response distributions, missingness, feasibility, measurement completeness and domain patterns. Do not create arbitrary summed risk scores. For instrument evaluation, consider expert content review, cognitive interviews, test-retest reliability and appropriate agreement statistics. Heterogeneous checklist items should not automatically be treated as one reflective scale. """)

 

   st.header("Ethics and privacy")

 

   st.write(""" Real research involving children requires institutional ethics approval, parent or guardian consent, age-appropriate child assent where applicable, secure data storage and an approved clinical referral pathway. Use coded identifiers and avoid entering direct personal identifiers. Do not upload identifiable child health information to external AI providers. """)

 

   st.header("Limitations")

 

   limitations = [

       "This is a research-stage prototype, not a validated diagnostic tool or medical device.",

       "The questionnaire has not yet been validated.",

       "WHO BMI-for-age z-scores are not calculated automatically; a verified age- and sex-specific z-score must be entered for the 5–17-year pathway.",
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
