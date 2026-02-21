import streamlit as st
import pandas as pd
import time

from agents import (
    extract_profile_json,
    generate_cover_letter_safe,
    generate_interview_questions
)

from utils import (
    extract_pdf_text,
    send_email_safe,
    load_css,
    mock_jobs
)

# ================= UI =================

st.set_page_config(layout="wide")
load_css()

st.title("TOPS Technologies — Agentic AI Job Application")

# ===== SECRET FIRST =====

api_key = st.secrets.get("GEMINI_API_KEY", None)

if not api_key:
    api_key = st.sidebar.text_input("Gemini API Key", type="password")

# ===== SIDEBAR OVERRIDE =====

manual_role = st.sidebar.text_input("Override Role")

uploaded = st.file_uploader("Upload Resume PDF", type=["pdf"])

if "tracker" not in st.session_state:
    st.session_state.tracker = pd.DataFrame(
        columns=["job","company","fallback","email"]
    )

logs = []

# ================= STEP 1 =================

if uploaded:

    with open(uploaded.name,"wb") as f:
        f.write(uploaded.read())

    resume_text = extract_pdf_text(uploaded.name)

    profile = extract_profile_json(resume_text, api_key)

    role = manual_role or (profile.get("role") if profile else "Software Developer")

    st.success(f"Detected Role: {role}")

    # ================= STEP 2 =================

    jobs = mock_jobs(role,"India")

    st.subheader("Jobs Identified")
    st.write(jobs)

    # ================= STEP 3 DISPATCH LOOP =================

    sender = st.sidebar.text_input("Email")
    password = st.sidebar.text_input("App Password", type="password")

    if st.button("Run Agent Dispatch"):

        for job in jobs:

            logs.append(f"[JOB] Processing {job['company']}")
            st.write(logs[-1])

            letter, fallback = generate_cover_letter_safe(
                resume_text,
                job,
                api_key
            )

            status = send_email_safe(
                sender,
                password,
                job["email"],
                f"Application — {job['title']}",
                letter,
                uploaded.name
            )

            st.session_state.tracker.loc[len(st.session_state.tracker)] = [
                job["title"],
                job["company"],
                fallback,
                status
            ]

            logs.append(f"[EMAIL] {status}")
            st.write(logs[-1])

            time.sleep(1)

    # ================= STEP 4 =================

    if st.button("Generate Interview Questions"):
        questions = generate_interview_questions(role, api_key)
        st.write(questions)

st.subheader("Tracker")
st.dataframe(st.session_state.tracker)