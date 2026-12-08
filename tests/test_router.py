from router import route_complaint

def test_billing():
    assert route_complaint("Billing") == "Billing Support"

def test_technical():
    assert route_complaint("Technical") == "Technical Support"

def test_refund():
    assert route_complaint("Refund") == "Refund Department"

def test_account():
    assert route_complaint("Account") == "Account Support"

def test_general():
    assert route_complaint("General") == "General Support"

def test_unknown():
    assert route_complaint("Unknown") == "Human Support"

def test_human_escalation():
    assert route_complaint("Billing",True) == "Human Support"