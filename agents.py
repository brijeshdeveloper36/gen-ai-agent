import google.generativeai as genai
import json
import time

# ===== RETRY DECORATOR =====

def retry(func):
    def wrapper(*args,**kwargs):
        for _ in range(2):
            try:
                return func(*args,**kwargs)
            except Exception:
                time.sleep(2)
        return None
    return wrapper

# ===== PROFILE EXTRACTION =====

@retry
def extract_profile_json(resume_text, api_key):

    if not api_key:
        return {"role":"Developer","skills":[],"experience_level":"junior"}

    genai.configure(api_key=api_key)

    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = f"""
Return JSON:
{{role,skills,experience_level}}

Resume:
{resume_text}
"""

    res = model.generate_content(prompt)

    try:
        return json.loads(res.text)
    except:
        return {"role":"Developer","skills":[],"experience_level":"junior"}

# ===== COVER LETTER SAFE =====

@retry
def generate_cover_letter_safe(resume_text, job, api_key):

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")

        prompt=f"""
Write unique cover letter.
Match skills to company {job['company']}.
Resume:
{resume_text}
"""

        res=model.generate_content(prompt)
        return res.text, False

    except:
        return f"""
Dear {job['company']},
I am excited to apply for {job['title']}.
Regards
""", True

# ===== INTERVIEW QUESTIONS =====

@retry
def generate_interview_questions(role, api_key):

    if not api_key:
        return ["Explain your projects"]

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt=f"Generate 10 interview questions for {role}"
    res=model.generate_content(prompt)
    return res.text