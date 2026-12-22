
def get_interview_questions(job_role):

    interview_database = {

        "Python Developer": [
            {
                "question": "What is Python?",
                "answer": "Python is a high-level, interpreted programming language known for its simple syntax."
            },
            {
                "question": "What are Python data types?",
                "answer": "Common Python data types include int, float, string, boolean, list, tuple, set and dictionary."
            },
            {
                "question": "What is a function in Python?",
                "answer": "A function is a reusable block of code that performs a specific task."
            },
            {
                "question": "What is OOP?",
                "answer": "Object-Oriented Programming is a programming approach based on classes and objects."
            },
            {
                "question": "What is a list in Python?",
                "answer": "A list is an ordered and mutable collection of elements."
            }
        ],

        "Data Analyst": [
            {
                "question": "What is Data Analysis?",
                "answer": "Data Analysis is the process of collecting, cleaning and analyzing data to find useful insights."
            },
            {
                "question": "What is SQL?",
                "answer": "SQL is a language used to store, retrieve and manage data in relational databases."
            },
            {
                "question": "What is Excel used for?",
                "answer": "Excel is used for data organization, calculations, analysis and visualization."
            },
            {
                "question": "What is Power BI?",
                "answer": "Power BI is a business intelligence tool used to create interactive reports and dashboards."
            },
            {
                "question": "What is Pandas?",
                "answer": "Pandas is a Python library used for data manipulation and analysis."
            }
        ],

        "AI Engineer": [
            {
                "question": "What is Artificial Intelligence?",
                "answer": "Artificial Intelligence enables machines to perform tasks that normally require human intelligence."
            },
            {
                "question": "What is Machine Learning?",
                "answer": "Machine Learning is a branch of AI that allows systems to learn patterns from data."
            },
            {
                "question": "What is Deep Learning?",
                "answer": "Deep Learning is a subset of machine learning that uses multi-layer neural networks."
            },
            {
                "question": "What is a Neural Network?",
                "answer": "A neural network is a computational model inspired by the human brain."
            },
            {
                "question": "What is NLP?",
                "answer": "Natural Language Processing helps computers understand and process human language."
            }
        ]
    }

    return interview_database.get(job_role, [])


def get_job_roles():

    return [
        "Python Developer",
        "Data Analyst",
        "AI Engineer"
    ]
