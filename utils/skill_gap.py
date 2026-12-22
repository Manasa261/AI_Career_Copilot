
def analyze_skill_gap(candidate_skills, target_job):

    job_skills = {
        "Python Developer": [
            "Python", "SQL", "Git",
            "Problem Solving", "OOP"
        ],

        "Data Analyst": [
            "Python", "SQL", "Excel",
            "Power BI", "Pandas", "NumPy"
        ],

        "AI Engineer": [
            "Python", "Machine Learning",
            "Deep Learning", "SQL",
            "Artificial Intelligence"
        ],

        "Machine Learning Engineer": [
            "Python", "Machine Learning",
            "NumPy", "Pandas", "Scikit-learn"
        ],

        "Web Developer": [
            "HTML", "CSS", "JavaScript", "React"
        ]
    }

    required_skills = job_skills.get(target_job, [])

    candidate_lower = [
        skill.lower() for skill in candidate_skills
    ]

    matched_skills = [
        skill for skill in required_skills
        if skill.lower() in candidate_lower
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill.lower() not in candidate_lower
    ]

    if required_skills:
        match_percentage = round(
            len(matched_skills) / len(required_skills) * 100,
            2
        )
    else:
        match_percentage = 0

    return {
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_percentage": match_percentage
    }
