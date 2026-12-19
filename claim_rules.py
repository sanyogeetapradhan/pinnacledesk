"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build a set of normalized (vendor, date) pairs from earlier claims
    def normalize_vendor(vendor: str) -> str:
        return " ".join(vendor.split()).upper()
    
    earlier_set = {(normalize_vendor(ec["vendor"]), ec["expense_date"]) for ec in earlier_claims}
    
    # Step 3: Initialize checks list
    checks = []
    
    # Step 4: Check FIN-001 (meal limit)
    grade = claim["grade"]
    amount = claim["amount"]
    limit = rules["meal_limit"].get(grade)
    
    if limit is not None:
        fin001_passed = amount <= limit
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"amount ₹{amount:,.2f} against grade {grade} limit ₹{limit:,.2f}",
            "passed": fin001_passed
        })
    else:
        # No known limit for this grade
        fin001_passed = False
        grade_desc = f"'{grade}'" if grade else "empty"
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"grade {grade_desc} has no known meal limit",
            "passed": False
        })
    
    # Step 5: Check FIN-003 (deadline)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense age deadline",
        "checked": f"expense date {claim['expense_date']} is {age_days} days old (deadline: {max_age} days)",
        "passed": fin003_passed
    })
    
    # Step 6: Check FIN-008 (duplicate)
    normalized_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        checks.append({
            "rule_id": "FIN-008",
            "name": "Duplicate claim",
            "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']} matches an earlier claim",
            "passed": False
        })
    else:
        checks.append({
            "rule_id": "FIN-008",
            "name": "Duplicate claim",
            "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']} is not a duplicate",
            "passed": True
        })
    
    # Step 7: Determine the decision
    # Refusals in priority order: FIN-008 (duplicate) takes precedence over FIN-003 (deadline)
    if not fin008_passed:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    
    if not fin003_passed:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    
    # If FIN-001 failed, go to manager review
    if not fin001_passed:
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    
    # All three passed: approve
    return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
