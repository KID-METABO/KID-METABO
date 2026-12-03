import streamlit as st
from datetime import date

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="KID-METABO SMART",
    page_icon="🧒",
    layout="wide"
)

# --------------------------------------------------
# DESIGN
# --------------------------------------------------

st.markdown(""" <style> .main { background-color: #f7fafc; } h1, h2, h3 { color: #12304a; } .hero { background: linear-gradient(120deg, #12304a, #167d8d); padding: 30px; border-radius: 15px; color: white; } .hero h1 { color: white; } .small-note { color: #64748b; font-size: 13px; } </style> """, unsafe_allow_html=True)

# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("🧒 KID-METABO SMART")
st.sidebar.caption("Pediatric Metabolic-Risk Research Prototype")

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Working Algorithm",
        "Questionnaire",
        "Calculations",
        "Gemini AI Assistant",
        "About the Research"
    ]
)

st.sidebar.divider()
st.sidebar.info(
    "Research-stage educational prototype. "
    "Not a diagnostic or treatment tool."
)

# --------------------------------------------------
# SESSION DATA
# --------------------------------------------------

if "answers" not in st.session_state:
    st.session_state.answers = {}

if "child_data" not in st.session_state:
    st.session_state.child_data = {}

# --------------------------------------------------
# MODULE 1: HOME
# --------------------------------------------------

if page == "Home":

    st.markdown(""" <div class="hero"> <h1>KID-METABO SMART</h1> <h3>Smarter Screening. Healthier Childhoods.</h3> <p> An AI-assisted digital framework for pediatric metabolic-risk screening and personalized family guidance in Kazakhstan. </p> </div> """, unsafe_allow_html=True)

    st.write("")

    st.header("Why this project matters")

    st.write(""" Childhood metabolic risk is influenced by multiple interacting factors, including nutrition, physical activity, sleep, family history, environmental conditions and growth patterns. Early identification of concerning patterns can support timely clinical assessment and appropriate family guidance. """)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Target age group", "5–17 years")

    with col2:
        st.metric("Core approach", "Integrated")

    with col3:
        st.metric("AI role", "Explanation")

    st.header("Our proposed solution")

    st.write(""" KID-METABO SMART combines: - A parent-assisted lifestyle questionnaire. - Pediatric anthropometric information. - Transparent, non-AI calculations. - A rules-based assessment pathway. - AI-assisted explanation of structured findings. - Family guidance and clinician review. """)

    st.success(
        "The clinical pathway is determined by transparent rules "
        "and clinician review, not by AI."
    )

    st.header("Who can benefit?")

    st.write(""" - Parents and caregivers. - Primary-care and pediatric healthcare professionals. - Researchers studying childhood metabolic health. - Public-health and preventive-care programmes. """)

    st.warning(
        "This is a research prototype. It has not been clinically "
        "validated and must not be used to diagnose or treat children."
    )

# --------------------------------------------------
# MODULE 2: WORKING ALGORITHM
# --------------------------------------------------

elif page == "Working Algorithm":

    st.title("⚙️ Working Algorithm")

    st.write(""" The proposed framework follows seven sequential stages. Each stage contributes information to the overall assessment. """)

    stages = [
        ("01", "Registration",
         "Enter basic demographic and relevant clinical information."),
        ("02", "Lifestyle questionnaire",
         "Collect information about nutrition, activity, sleep and family history."),
        ("03", "Anthropometric assessment",
         "Record height, weight and other standardized measurements."),
        ("04", "Transparent calculations",
         "Calculate BMI and organize measurements for pediatric interpretation."),
        ("05", "Rules-based assessment",
         "Identify patterns requiring routine review, additional assessment or urgent attention."),
        ("06", "AI-assisted explanation",
         "Gemini may explain structured findings in understandable language."),
        ("07", "Clinical review and follow-up",
         "A qualified healthcare professional reviews findings and decides the next steps.")
    ]

    for number, title, description in stages:
        with st.container(border=True):
            st.subheader(f"{number} — {title}")
            st.write(description)

    st.header("Proposed assessment pathways")

    pathways = [
        ("Pathway A", "No immediate concern identified",
         "Provide general preventive health education."),
        ("Pathway B", "Lifestyle-related concerns",
         "Discuss healthy routines and family-based lifestyle support."),
        ("Pathway C", "Anthropometric concern",
         "Recommend appropriate pediatric growth assessment by a clinician."),
        ("Pathway D", "Clinical risk factors",
         "Recommend clinician-led evaluation and investigations when indicated."),
        ("Pathway E", "Urgent warning signs",
         "Direct the family to appropriate urgent medical assessment.")
    ]

    for name, heading, description in pathways:
        st.markdown(f"**{name}: {heading}**")
        st.write(description)

    st.info(
        "These are proposed research pathways, not validated "
        "clinical classifications. A clinician must review the child."
    )

    st.subheader("Clinical override")

    st.write(""" Clinical judgment takes priority over automated outputs. A concerning symptom or clinical finding must not be ignored because a questionnaire or calculation appears reassuring. """)

# --------------------------------------------------
# MODULE 3: QUESTIONNAIRE
# --------------------------------------------------

elif page == "Questionnaire":

    st.title("📋 Pediatric Lifestyle Questionnaire")

    st.write(""" This parent-assisted questionnaire explores lifestyle and background factors relevant to pediatric metabolic health. Use fictional information for demonstrations. """)

    with st.form("pediatric_questionnaire"):

        st.subheader("A. Family and medical history")

        family_history = st.multiselect(
            "Does the child have a family history of any of the following?",
            [
                "Type 2 diabetes",
                "High blood pressure",
                "High cholesterol",
                "Obesity",
                "Cardiovascular disease",
                "None known"
            ]
        )

        medical_history = st.text_area(
            "Relevant medical history or current concerns",
            placeholder="Enter details if applicable"
        )

        st.divider()
        st.subheader("B. Nutrition")

        fruit_vegetables = st.selectbox(
            "How frequently does the child eat fruits and vegetables?",
            [
                "Daily",
                "Several times per week",
                "Rarely",
                "Not sure"
            ]
        )

        sugary_drinks = st.selectbox(
            "How frequently does the child consume sugary drinks?",
            [
                "Rarely or never",
                "1–2 times per week",
                "3–6 times per week",
                "Daily",
                "Several times daily"
            ]
        )

        breakfast = st.selectbox(
            "Does the child usually eat breakfast?",
            ["Every day", "Sometimes", "Rarely", "Never"]
        )

        fast_food = st.selectbox(
            "How frequently does the child eat fast food?",
            [
                "Rarely",
                "1–2 times per week",
                "3–6 times per week",
                "Daily"
            ]
        )

        st.divider()
        st.subheader("C. Physical activity")

        activity = st.selectbox(
            "How much physical activity does the child usually perform?",
            [
                "Less than 30 minutes daily",
                "30–59 minutes daily",
                "About 60 minutes daily",
                "More than 60 minutes daily",
                "Not sure"
            ]
        )

        screen_time = st.selectbox(
            "Approximate recreational screen time per day",
            [
                "Less than 1 hour",
                "1–2 hours",
                "3–4 hours",
                "More than 4 hours",
                "Not sure"
            ]
        )

        st.divider()
        st.subheader("D. Sleep")

        sleep = st.selectbox(
            "How would you describe the child's usual sleep?",
            [
                "Regular and adequate",
                "Sometimes insufficient",
                "Frequently insufficient",
                "Irregular sleep schedule",
                "Not sure"
            ]
        )

        st.divider()
        st.subheader("E. Psychosocial and environmental factors")

        stress = st.selectbox(
            "Has the child experienced significant stress recently?",
            ["No", "Mild", "Moderate", "Severe", "Prefer not to say"]
        )

        environment = st.selectbox(
            "Does the child have access to safe places for physical activity?",
            ["Yes", "Limited access", "No", "Not sure"]
        )

        additional = st.text_area(
            "Additional information (optional)"
        )

        submitted = st.form_submit_button(
            "Save Questionnaire",
            use_container_width=True
        )

    if submitted:

        st.session_state.answers = {
            "Family history": family_history,
            "Medical history": medical_history,
            "Fruit and vegetables": fruit_vegetables,
            "Sugary drinks": sugary_drinks,
            "Breakfast": breakfast,
            "Fast food": fast_food,
            "Physical activity": activity,
            "Screen time": screen_time,
            "Sleep": sleep,
            "Stress": stress,
            "Activity environment": environment,
            "Additional information": additional
        }

        st.success("Questionnaire information saved in this session.")

    if st.session_state.answers:

        st.subheader("Saved questionnaire summary")

        for key, value in st.session_state.answers.items():
            st.write(f"**{key}:** {value}")

# --------------------------------------------------
# MODULE 4: CALCULATIONS
# --------------------------------------------------

elif page == "Calculations":

    st.title("📊 Anthropometric Calculations")

    st.write(""" Enter basic measurements to calculate Body Mass Index (BMI). BMI is calculated as weight in kilograms divided by height in metres squared. """)

    with st.form("anthropometry_form"):

        child_age = st.number_input(
            "Age in completed years",
            min_value=5,
            max_value=17,
            value=10
        )

        sex = st.selectbox(
            "Sex used for pediatric growth-reference selection",
            ["Female", "Male"]
        )

        height = st.number_input(
            "Height (cm)",
            min_value=50.0,
            max_value=220.0,
            value=140.0,
            step=0.5
        )

        weight = st.number_input(
            "Weight (kg)",
            min_value=10.0,
            max_value=200.0,
            value=35.0,
            step=0.5
        )

        measurement_date = st.date_input(
            "Measurement date",
            value=date.today()
        )

        calculate = st.form_submit_button(
            "Calculate BMI",
            use_container_width=True
        )

    if calculate:

        if height <= 0 or weight <= 0:
            st.error("Please enter valid measurements.")

        else:

            height_m = height / 100
            bmi = weight / (height_m ** 2)

            st.session_state.child_data = {
                "age": child_age,
                "sex": sex,
                "height_cm": height,
                "weight_kg": weight,
                "measurement_date": str(measurement_date),
                "bmi": round(bmi, 2)
            }

            st.success("BMI calculated successfully.")

            col1, col2, col3 = st.columns(3)

            col1.metric("Height", f"{height} cm")
            col2.metric("Weight", f"{weight} kg")
            col3.metric("BMI", f"{bmi:.2f}")

            st.latex(r"BMI = \frac{Weight\ (kg)}{Height\ (m)^2}")

            st.warning(""" BMI alone cannot classify a child as overweight or obese. Pediatric interpretation requires an age- and sex-specific BMI-for-age growth reference, such as the WHO 2007 reference for ages 5–19 years. This prototype does not yet calculate BMI-for-age z-scores or assign pediatric weight categories. """)

# --------------------------------------------------
# MODULE 5: GEMINI AI ASSISTANT
# --------------------------------------------------

elif page == "Gemini AI Assistant":

    st.title("🤖 Gemini AI Assistant")

    st.write(""" This module is designed to explain structured questionnaire and anthropometric information in simple language. AI does not diagnose, classify pediatric risk, prescribe treatment or replace clinical judgment. """)

    st.info(
        "First deploy the website. Gemini integration requires a "
        "Google Gemini API key added securely through Streamlit Secrets."
    )

    if not st.session_state.answers and not st.session_state.child_data:

        st.warning(
            "Complete the questionnaire or anthropometric module first."
        )

    else:

        st.subheader("Available information")

        if st.session_state.child_data:
            st.write("**Anthropometric information:**")
            st.json(st.session_state.child_data)

        if st.session_state.answers:
            st.write("**Questionnaire information:**")
            st.json(st.session_state.answers)

        question = st.text_area(
            "What would you like the AI assistant to explain?",
            placeholder="Explain the lifestyle findings in simple language."
        )

        if st.button("Generate Explanation"):

            if not question.strip():
                st.error("Please enter a question.")

            else:

                try:

                    from google import genai

                    api_key = st.secrets["GEMINI_API_KEY"]

                    model_name = st.secrets.get(
                        "GEMINI_MODEL",
                        "gemini-2.5-flash"
                    )

                    client = genai.Client(api_key=api_key)

                    prompt = f""" You are an educational assistant in a pediatric metabolic-health research prototype. Explain the supplied information in clear, non-alarming language. STRICT RULES: - Do not diagnose any disease. - Do not independently classify pediatric risk. - Do not calculate or invent growth z-scores. - Do not prescribe medicines or supplements. - Do not recommend restrictive diets or calorie limits. - Do not replace a qualified healthcare professional. - Explain when clinician assessment may be appropriate. - Clearly state uncertainty and limitations. - Do not invent missing patient information. Structured questionnaire: {st.session_state.answers} Structured measurements: {st.session_state.child_data} User question: {question} """

                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt
                    )

                    st.subheader("AI Explanation")
                    st.write(response.text)

                    st.caption(
                        "AI-generated educational explanation. "
                        "Clinical review is required."
                    )

                except KeyError:

                    st.error(
                        "Gemini API key is not configured yet. "
                        "We will add it after deployment."
                    )

                except Exception as error:

                    st.error(
                        "The AI service could not respond. "
                        "Check the API configuration and try again."
                    )

                    st.caption(str(error))

# --------------------------------------------------
# MODULE 6: ABOUT THE RESEARCH
# --------------------------------------------------

elif page == "About the Research":

    st.title("📚 About the Research")

    st.header("Research title")

    st.write(""" KID-METABO SMART: Development of an AI-Assisted Digital Framework for Pediatric Metabolic-Risk Screening and Personalized Family Guidance in Kazakhstan. """)

    st.header("Research aim")

    st.write(""" To develop a culturally adaptable digital framework integrating lifestyle questionnaire findings, standardized pediatric anthropometry and clinician-led assessment to support personalized family guidance and appropriate clinical referral. """)

    st.header("Specific objectives")

    objectives = [
        "Identify relevant lifestyle and family-history factors.",
        "Develop a structured parent-assisted questionnaire.",
        "Integrate transparent anthropometric calculations.",
        "Design a rules-based assessment and referral pathway.",
        "Explore AI-assisted explanation of structured findings.",
        "Propose a framework for future clinical evaluation."
    ]

    for objective in objectives:
        st.markdown(f"- {objective}")

    st.header("Proposed methodology")

    st.write(""" The project is structured as a digital framework development study. Its proposed stages include literature review, selection of relevant variables, questionnaire development, algorithm design, prototype development, expert review and future validation planning. """)

    st.header("Ethics and privacy")

    st.write(""" Any future research involving children must follow institutional ethics requirements, including parental consent and child assent where appropriate. Public demonstrations should use fictional or synthetic data. Identifiable child information must not be entered into the AI assistant. """)

    st.header("Limitations")

    st.write(""" - The prototype is not clinically validated. - It does not diagnose metabolic disease. - BMI-for-age z-score calculation is not yet implemented. - Questionnaire findings are not a validated risk score. - AI-generated explanations may be inaccurate. - Clinical decisions remain the responsibility of healthcare professionals. """)

    st.header("Future development")

    st.write(""" Future work may include validated pediatric growth-reference integration, expert assessment of the algorithm, usability testing, privacy evaluation and prospective clinical validation following appropriate ethical approval. """)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "KID-METABO SMART | Research-stage prototype | "
    "Not intended for diagnosis or treatment."
)
