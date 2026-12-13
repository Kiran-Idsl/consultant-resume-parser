from services.skills_config import SKILL_ALIASES
import re
from datetime import date
import phonenumbers
import requests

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

    # Priority 1: Find international phone numbers.
    matches = phonenumbers.PhoneNumberMatcher(
        text,
        None,
        leniency=phonenumbers.Leniency.POSSIBLE
    )

    for match in matches:

        phone = match.number

        if phonenumbers.is_possible_number(phone):

            return phonenumbers.format_number(
                phone,
                phonenumbers.PhoneNumberFormat.E164
            )

    # Priority 2: Find Indian mobile numbers near a phone label.
    labelled_pattern = re.compile(
        r'(?:mobile|phone|contact(?:\s*no)?|tel)'
        r'\s*[:\-]?\s*'
        r'(\+?91[\s().-]*)?'
        r'([6-9](?:[ \t().-]*\d){9})',
        re.IGNORECASE
    )

    match = labelled_pattern.search(text)

    if match:

        country_code = match.group(1)
        mobile = re.sub(r'\D', '', match.group(2))

        if len(mobile) == 10:

            if country_code:
                return "+91" + mobile

            return mobile

    # Priority 3: Find an Indian mobile number anywhere in the resume.
    # This handles numbers appearing alone in the resume header.
    mobile_pattern = re.compile(
        r'(?<!\d)'
        r'(\+?91[ \t().-]*)?'
        r'([6-9](?:[ \t().-]*\d){9})'
        r'(?!\d)'
    )

    for match in mobile_pattern.finditer(text):

        country_code = match.group(1)
        mobile = re.sub(r'\D', '', match.group(2))

        if len(mobile) == 10:

            if country_code:
                return "+91" + mobile

            return mobile

    return None




def extract_name(text):

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    # Priority 1: Find an explicitly labelled Name field.
    name_patterns = [
        r'\bName\s*:\s*([A-Za-z][A-Za-z .]+)',
        r'\bCandidate\s+Name\s*:\s*([A-Za-z][A-Za-z .]+)'
    ]

    for pattern in name_patterns:

        name_match = re.search(
            r'(?im)^\s*(?:candidate\s+)?Name\s*:\s*([A-Za-z][A-Za-z .]+)',
            text
        )

        if name_match:

            name = name_match.group(1).strip()

            if name:
                return name

    # Words that indicate a heading, job title or other information.
    ignored_words = [
        "resume",
        "curriculum vitae",
        "cv",
        "personal profile",
        "personal details",
        "computer skills",
        "technical skills",
        "career objective",
        "work experience",
        "education",
        "education profile",
        "professional summary",
        "engineer",
        "developer",
        "software",
        "testing",
        "manager",
        "consultant",
        "analyst",
        "husband",
        "father",
        "mother",
        "wife",
        "dob",
        "date of birth",
        "contact",
        "email",
        "mobile",
        "phone",
        "address",
        "location"
    ]

    # Priority 2: Look for the candidate's name near the top.
    for line in lines[:15]:

        # Remove job title appearing after a dash.
        name = re.split(r'\s+[–—-]\s+', line)[0].strip()

        # Remove content appearing after a pipe.
        name = name.split("|")[0].strip()

        lower_name = name.lower()

        # Ignore headings and personal-detail labels.
        if any(word in lower_name for word in ignored_words):
            continue

        if "@" in name:
            continue

        if re.search(r'\d', name):
            continue

        if "," in name or ":" in name:
            continue

        if len(name) > 40:
            continue

        # Allow initials and names containing spaces.
        if re.fullmatch(
            r'[A-Za-z]+(?:\.?[ ]+[A-Za-z]+\.?){0,4}',
            name
        ):
            return name

    return None






def extract_skills(text):

    found_skills = []

    for skill, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            if skill == "C":

                pattern = (
                    r'(?<![A-Za-z0-9.+#])'
                    + re.escape(alias)
                    + r'(?![A-Za-z0-9+#])'
                )

                # Check C only when a skills section exists.
                if not re.search(
                    r'(?im)^\s*(technical skills|computer skills|'
                    r'key skills|skills|programming languages)'
                    r'\s*:?.*$',
                    text
                ):
                    continue

                if re.search(pattern, text, re.IGNORECASE):
                    found_skills.append(skill)
                    break

            else:

                pattern = (
                    r'(?<![A-Za-z0-9])'
                    + re.escape(alias)
                    + r'(?![A-Za-z0-9])'
                )

                if re.search(pattern, text, re.IGNORECASE):
                    found_skills.append(skill)
                    break

    return found_skills


def extract_state(text):

    if not text:
        return None

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    # Priority 1: Recognize known Indian cities.
    # This avoids incorrect or ambiguous geocoding results.
    CITY_STATE_MAP = {
        "hyderabad": "Telangana",
        "secunderabad": "Telangana",
        "tolichowki": "Telangana",
        "warangal": "Telangana",
        "karimnagar": "Telangana",
        "nizamabad": "Telangana",

        "chittoor": "Andhra Pradesh",
        "vijayawada": "Andhra Pradesh",
        "guntur": "Andhra Pradesh",
        "visakhapatnam": "Andhra Pradesh",
        "tirupati": "Andhra Pradesh",
        "biccavolu": "Andhra Pradesh",
        "kapavaram": "Andhra Pradesh",
        "mandamarri": "Telangana",
        "mancherial": "Telangana",

        "bengaluru": "Karnataka",
        "bangalore": "Karnataka",
        "chennai": "Tamil Nadu",
        "mumbai": "Maharashtra",
        "pune": "Maharashtra",
        "delhi": "Delhi"
    }

    # Check the resume for known city names.
    for city, state in CITY_STATE_MAP.items():

        pattern = r'\b' + re.escape(city) + r'\b'

        if re.search(pattern, text, re.IGNORECASE):

            print("CITY FOUND:", city)
            print("STATE FROM CITY:", state)

            return state

    # Priority 2: Check explicit state names in location-related lines.
    location_pattern = re.compile(
        r'\b(location|address|native\s+place|'
        r'hometown|residing|district|city|state)\b',
        re.IGNORECASE
    )

    for line in lines:

        if location_pattern.search(line):

            for state in STATES:

                pattern = (
                    r'\b' +
                    r'\s*'.join(
                        re.escape(part)
                        for part in state.split()
                    ) +
                    r'\b'
                )

                if re.search(pattern, line, re.IGNORECASE):

                    print("STATE FOUND IN LOCATION:", state)

                    return state

    # Priority 3: Check the first 20 lines for explicit states.
    for line in lines[:20]:

        for state in STATES:

            pattern = (
                r'\b' +
                r'\s*'.join(
                    re.escape(part)
                    for part in state.split()
                ) +
                r'\b'
            )

            if re.search(pattern, line, re.IGNORECASE):

                print("STATE FOUND IN HEADER:", state)

                return state

    # Priority 4: Use geocoding for labelled locations.
    location_candidates = []

    labelled_pattern = re.compile(
        r'^\s*(?:current\s+)?'
        r'(?:location|address|native\s+place|place)'
        r'\s*[:\-]\s*(.*)$',
        re.IGNORECASE
    )

    section_pattern = re.compile(
        r'^\s*(?:professional summary|technical skills|'
        r'education|professional experience|work experience|'
        r'projects|responsibilities|certifications)\s*:?\s*$',
        re.IGNORECASE
    )

    for index, line in enumerate(lines):

        match = labelled_pattern.search(line)

        if match:

            value = match.group(1).strip()

            if value:
                location_candidates.append(value)

            else:
                for next_line in lines[index + 1:index + 4]:

                    if section_pattern.search(next_line):
                        break

                    location_candidates.append(next_line)

    location_candidates = list(dict.fromkeys(
        candidate.strip()
        for candidate in location_candidates
        if candidate.strip() and len(candidate) <= 100
    ))

    print("LOCATION CANDIDATES:", location_candidates)

    for location in location_candidates[:5]:

        print("CHECKING LOCATION:", location)

        state = get_state_from_location(location)

        print("GEOCODING RESULT:", state)

        if state:
            return state

    return None


def extract_education(text):

    clean_text = text.replace("\r", "\n")
    clean_text = re.sub(r'\n+', '\n', clean_text)
    clean_text = re.sub(r'[•▪●]', ' ', clean_text)

    education_pattern = re.compile(
        r'(?im)^\s*(?:education\s+profile|education|'
        r'educational\s+qualifications|academic\s+qualifications|'
        r'academic\s+details|qualifications?)\s*:?\s*$'
    )

    start_match = education_pattern.search(clean_text)

    if not start_match:
        return None

    education_text = clean_text[start_match.end():]

    # Stop at the next section heading or known skill content.
    stop_pattern = re.compile(
        r'(?im)^\s*(?:computer\s+skills|technical\s+skills|'
        r'professional\s+experience|work\s+experience|'
        r'experience|career\s+objective|strengths|'
        r'hobbies|personal\s+profile|personal\s+details|'
        r'certifications|projects|declaration|'
        r'achievements|languages\s+known|thanks|regards)\s*:?\s*$'
        r'|^\s*(?:Thanks\s*&?\s*Regards|Regards|Thank\s+you)\b'
        r'|^\s*(?:Windows\s*[- ]?\s*\d+|'
        r'Ms[- ]?word|MS[- ]?Office|'
        r'Knowledge\s+of\s+System\s+operating)\b',
        re.IGNORECASE | re.MULTILINE
    )

    stop_match = stop_pattern.search(education_text)

    print(
        "EDUCATION STOP MATCH:",
        stop_match.group(0) if stop_match else "NOT FOUND"
    )

    if stop_match:
        education_text = education_text[:stop_match.start()]

    # Remove unnecessary table headings.
    remove_patterns = [
        r'\bSCHOOL\s*/\s*COLLEGE\b',
        r'\bYEAR\s+OF\s+PASSING\b',
        r'\bPERCENTAGE\b',
        r'\bQUALIFICATION\b'
    ]

    for pattern in remove_patterns:
        education_text = re.sub(
            pattern,
            '',
            education_text,
            flags=re.IGNORECASE
        )

    # Clean extra spaces and line breaks.
    education_text = re.sub(r'[ \t]+', ' ', education_text)
    education_text = re.sub(r'\n+', ' ', education_text)
    education_text = re.sub(r'\s+', ' ', education_text)

    education_text = education_text.strip(" :-\n\t")

    return education_text if education_text else None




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



def get_state_from_location(location_text):

    if not location_text:
        return None

    try:

        response = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": location_text,
                "format": "json",
                "addressdetails": 1,
                "countrycodes": "in",
                "limit": 5
            },
            headers={
                "User-Agent": "ConsultantResumeParser/1.0"
            },
            timeout=10
        )

        response.raise_for_status()

        for result in response.json():

            address = result.get("address", {})

            # Accept only locations inside India.
            if address.get("country_code", "").lower() != "in":
                continue

            state = address.get("state")

            if not state:
                continue

            # Accept only Indian states and union territories.
            for indian_state in STATES:

                if state.strip().lower() == indian_state.lower():

                    print("STATE FOUND:", indian_state)

                    return indian_state

    except requests.RequestException as error:

        print("GEOCODING ERROR:", error)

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
