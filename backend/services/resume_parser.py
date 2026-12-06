
import re
from datetime import date

# Common technical skills
SKILLS = [
    "Java", "Python", "JavaScript", "TypeScript",
    "Angular", "React", "Node.js",
    "Spring Boot", "Spring", "Hibernate",
    "Microservices", "REST API", "HTML", "CSS",
    "SQL", "MySQL", "PostgreSQL", "MongoDB",
    "AWS", "Azure", "Docker", "Kubernetes",
    "Git", "Jenkins", "C", "C++"
]

# Indian states and union territories
STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam",
    "Bihar", "Chhattisgarh", "Goa", "Gujarat",
    "Haryana", "Himachal Pradesh", "Jharkhand",
    "Karnataka", "Kerala", "Madhya Pradesh",
    "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
    "Nagaland", "Odisha", "Punjab", "Rajasthan",
    "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Delhi", "Jammu and Kashmir", "Ladakh",
    "Puducherry", "Chandigarh"
]


def extract_email(text):

    match = re.search(
        r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',
        text
    )

    return match.group(0) if match else None


def extract_mobile(text):

    match = re.search(
        r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)',
        text
    )

    if match:
        return re.sub(r'\D', '', match.group(0))[-10:]

    return None


def extract_name(text):

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    ignored_words = [
        "resume", "curriculum vitae", "cv",
        "profile", "email", "mobile", "phone",
        "contact", "linkedin", "github"
    ]

    for line in lines[:10]:

        lower_line = line.lower()

        if any(word in lower_line for word in ignored_words):
            continue

        if "@" in line or re.search(r'\d', line):
            continue

        if len(line) > 60:
            continue

        if len(line.split()) <= 5:
            return line

    return None


def extract_skills(text):

    found_skills = []

    for skill in SKILLS:

        pattern = r'(?<![A-Za-z0-9])' + re.escape(skill) + r'(?![A-Za-z0-9])'

        if re.search(pattern, text, re.IGNORECASE):

            found_skills.append(skill)

    return found_skills


def extract_state(text):

    for state in STATES:

        pattern = r'\b' + re.escape(state) + r'\b'

        if re.search(pattern, text, re.IGNORECASE):

            return state

    return None


def extract_education(text):

    lines = text.splitlines()

    education_keywords = [
        "education", "qualification", "academic"
    ]

    for index, line in enumerate(lines):

        if any(keyword in line.lower()
               for keyword in education_keywords):

            result = []

            for next_line in lines[index + 1:index + 6]:

                if next_line.strip():

                    result.append(next_line.strip())

            if result:
                return " ".join(result)

    return None


def extract_age(text):

    dob_pattern = (
        r'\b(?:DOB|Date of Birth|Birth Date)\s*[:\-]?\s*'
        r'(\d{1,2}[-/]\d{1,2}[-/]\d{4})\b'
    )

    match = re.search(dob_pattern, text, re.IGNORECASE)

    if not match:
        return None

    dob_text = match.group(1)

    for fmt in ("%d-%m-%Y", "%d/%m/%Y",
                "%m-%d-%Y", "%m/%d/%Y"):

        try:
            from datetime import datetime

            dob = datetime.strptime(dob_text, fmt).date()
            today = date.today()

            if dob > today:
                return None

            age = today.year - dob.year

            if (today.month, today.day) < (dob.month, dob.day):
                age -= 1

            return age if 0 <= age <= 120 else None

        except ValueError:
            continue

    return None


def parse_resume_text(text):

    return {
        "consultantName": extract_name(text),
        "mobileNumber": extract_mobile(text),
        "age": extract_age(text),
        "email": extract_email(text),
        "technicalSkills": extract_skills(text),
        "state": extract_state(text),
        "education": extract_education(text)
    }
