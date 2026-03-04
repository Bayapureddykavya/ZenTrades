
import re

def extract(transcript: str):

    lower = transcript.lower()

    data = {
        "account_id": None,
        "company_name": None,
        "business_hours": {},
        "office_address": None,
        "services_supported": [],
        "emergency_definition": [],
        "emergency_routing_rules": {},
        "non_emergency_routing_rules": {},
        "call_transfer_rules": {},
        "integration_constraints": [],
        "questions_or_unknowns": [],
        "notes": ""
    }

    # Company name
    match = re.search(r"(company name is|called)\s+([A-Za-z0-9 &]+)", transcript, re.IGNORECASE)
    if match:
        data["company_name"] = match.group(2).strip()
        data["account_id"] = data["company_name"].lower().replace(" ", "_")
    else:
        data["questions_or_unknowns"].append("Company name missing")

    # Business hours
    hours_match = re.search(r"(monday.*?friday.*?\d{1,2}\s?(am|pm).+?\d{1,2}\s?(am|pm))", lower)
    if hours_match:
        data["business_hours"]["raw"] = hours_match.group(1)
    else:
        data["questions_or_unknowns"].append("Business hours missing")

    # Services
    for service in ["sprinkler", "fire alarm", "hvac", "electrical"]:
        if service in lower:
            data["services_supported"].append(service.title())

    # Emergency definitions
    if "emergency" in lower:
        data["emergency_definition"].append("Caller states emergency condition")

    # Integration constraints
    never_rules = re.findall(r"never .*", lower)
    data["integration_constraints"].extend(never_rules)

    return data
