DEPARTMENT_MAP = {
    "Billing": "Billing Support",
    "Technical": "Technical Support",
    "Refund": "Refund Department",
    "Account": "Account Support",
    "General": "General Support",
}


def route_complaint(category,requires_escalation = False):
    
    if requires_escalation:
        return "Human Support"
    
    return DEPARTMENT_MAP.get(category, "Human Support")
