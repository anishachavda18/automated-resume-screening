def calculate_match(resume_skills, required_skills):

    resume_skills = set(
        skill.lower() for skill in resume_skills
    )

    required_skills = set(
        skill.lower() for skill in required_skills
    )

    if not required_skills:
        return 0, [], []

    matched_skills = resume_skills.intersection(
        required_skills
    )

    missing_skills = required_skills - resume_skills

    match_percentage = (
        len(matched_skills) / len(required_skills)
    ) * 100

    return (
        round(match_percentage, 2),
        list(matched_skills),
        list(missing_skills)
    )