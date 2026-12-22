import re


def classify_intent(question: str) -> str:
    q = question.lower().strip()

    # Greeting
    if re.search(r"^(hi|hello|hey|good morning|good afternoon|good evening)\b", q):
        return "greeting"

    # Unrelated questions
    unrelated_keywords = [
        "weather", "temperature", "news", "cricket",
        "football", "stock market", "recipe", "capital of"
    ]

    if any(word in q for word in unrelated_keywords):
        return "unknown"

    # All projects
    if any(phrase in q for phrase in [
        "all projects", "list projects", "my projects",
        "show projects", "projects have you"
    ]):
        return "all_projects"

    # Frontend
    if any(word in q for word in [
        "frontend", "front end", "user interface",
        "ui design", "css", "react interface"
    ]):
        return "frontend"

    # Project details
    if any(word in q for word in [
        "project", "rfp", "fraud detection",
        "travel planning", "knowledge retrieval"
    ]):
        return "project_details"

    # Skills
    if any(word in q for word in [
        "skills", "technologies", "programming languages",
        "technical stack", "tools", "frameworks"
    ]):
        return "skills"

    # Education
    if any(word in q for word in [
        "education", "qualification", "degree",
        "college", "university", "gpa"
    ]):
        return "education"

    # Achievements
    if any(word in q for word in [
        "achievement", "awards", "certificates",
        "accomplishments"
    ]):
        return "achievements"

    # Availability
    if any(word in q for word in [
        "availability", "notice period", "joining date",
        "join", "last working day"
    ]):
        return "availability"

    # Experience and compensation
    if any(word in q for word in [
        "experience", "responsibilities", "current role",
        "work experience", "previous ctc", "current ctc",
        "expected ctc", "salary", "lpa", "company"
    ]):
        return "experience"

    return "unknown"
