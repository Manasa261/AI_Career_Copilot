
def recommend_jobs(candidate_skills):

    job_database = {
        "Python Developer": [
            "Python", "SQL", "Git", "Problem Solving"
        ],

        "Data Analyst": [
            "Python", "SQL", "Excel", "Power BI",
            "Pandas", "NumPy"
        ],

        "Machine Learning Engineer": [
            "Python", "Machine Learning",
            "NumPy", "Pandas", "Scikit-learn"
        ],

        "Web Developer": [
            "HTML", "CSS", "JavaScript", "React"
        ],

        "AI Engineer": [
            "Python", "Machine Learning",
            "Deep Learning", "Artificial Intelligence"
        ]
    }

    recommendations = []

    candidate_skills_lower = [
        skill.lower() for skill in candidate_skills
    ]

    for job, required_skills in job_database.items():

        matched_skills = [
            skill for skill in required_skills
            if skill.lower() in candidate_skills_lower
        ]

        missing_skills = [
            skill for skill in required_skills
            if skill.lower() not in candidate_skills_lower
        ]

        match_percentage = (
            len(matched_skills) / len(required_skills)
        ) * 100

        recommendations.append({
            "job": job,
            "match": round(match_percentage, 2),
            "matched_skills": matched_skills,
            "missing_skills": missing_skills
        })

    recommendations.sort(
        key=lambda x: x["match"],
        reverse=True
    )

    return recommendations
