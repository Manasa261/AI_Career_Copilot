
import PyPDF2
import re

def extract_resume_text(pdf_file):
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text


def identify_skills(resume_text):

    skills_database = [
        "Python", "Java", "C++", "SQL", "MySQL",
        "Excel", "Power BI", "Tableau",
        "Machine Learning", "Deep Learning",
        "Artificial Intelligence", "Data Analysis",
        "Pandas", "NumPy", "Scikit-learn",
        "HTML", "CSS", "JavaScript",
        "React", "Git", "GitHub",
        "Communication", "Problem Solving"
    ]

    found_skills = []
    resume_lower = resume_text.lower()

    for skill in skills_database:
        pattern = r'(?<![a-z0-9])' + re.escape(skill.lower()) + r'(?![a-z0-9])'

        if re.search(pattern, resume_lower):
            found_skills.append(skill)

    return found_skills


def generate_feedback(found_skills):

    if len(found_skills) >= 10:
        return "Good! Your resume contains several relevant skills."

    elif len(found_skills) >= 5:
        return "Good start! Add more relevant technical skills."

    else:
        return "Try highlighting more relevant skills."
