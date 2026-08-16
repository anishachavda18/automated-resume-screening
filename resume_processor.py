from pypdf import PdfReader

SKILLS = [
    "python",
    "java",
    "c++",
    "c",
    "sql",
    "mysql",
    "mongodb",
    "flask",
    "django",
    "html",
    "css",
    "javascript",
    "react",
    "spring boot",
    "laravel",
    "php",
    "pandas",
    "numpy",
    "scikit-learn",
    "machine learning",
    "data science"
]

def extract_text_from_pdf(file_path):

    reader = PdfReader(file_path)

    text =""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"
    return text

def extract_skills(text):

    text = text.lower()

    found_skills = []

    for skill in SKILLS:

        if skill in text:
            found_skills.append(skill)

    return found_skills