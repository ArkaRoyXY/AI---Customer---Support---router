def validate_complaint(complaint):
    if not complaint:
        return "Complaint can't be empty !!\t"
    if len(complaint) > 2000:
        return "Complaint too long !!\t"
    return None
