# Module 4: Code generation plan

## Steps to implement decide_claim()

- [x] **Step 1:** Parse the expense_date string to a `datetime.date` object using `date.fromisoformat()`.

- [x] **Step 2:** Build a set of normalized (vendor, date) pairs from `earlier_claims`. Normalize each vendor with `" ".join(vendor.split()).upper()` to handle capitals and extra spaces. Each pair is `(normalized_vendor, expense_date_string)`.

- [x] **Step 3:** Initialize an empty list `checks = []` to collect the three check results.

- [x] **Step 4:** Check FIN-001 (meal limit). Get the limit from `rules["meal_limit"].get(claim["grade"])`. If the limit exists and `claim["amount"] <= limit`, the check passes. Otherwise it fails. Add a check dict to `checks` with `rule_id="FIN-001"`, `name="Meal limit for grade"`, `checked=` description of what was compared, and `passed=` boolean.

- [x] **Step 5:** Check FIN-003 (deadline). Calculate the age in days: `(today - expense_date).days`. If age is at most `rules["max_age_days"]` (30), the check passes. Otherwise it fails. Add a check dict to `checks`.

- [x] **Step 6:** Check FIN-008 (duplicate). Normalize the current claim's vendor the same way as step 2. Check if `(normalized_vendor, claim["expense_date"])` is in the set built in step 2. If it's in the set, the check fails (duplicate found). Otherwise it passes. Add a check dict to `checks`.

- [x] **Step 7:** Determine the decision. If FIN-003 failed (past deadline), return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`. If FIN-008 failed (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`. If FIN-001 failed or the grade has no known limit, return `{"decision": "manager_review", "decided_by": "", "checks": checks}`. If all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`.

## Verification after implementation

After writing the code, I will:
- Run `uv run pytest tests/test_module4.py` to verify all 11 tests pass.
- Run `uv run pytest` to confirm earlier modules' tests still pass.
- Run the integration test with RC-14.png.
- Run `uv run check.py` to verify code quality.
