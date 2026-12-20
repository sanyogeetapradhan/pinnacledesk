# Module 4 Requirements: Claim decision in code

## Goal
Decide whether a confirmed expense claim is approved, refused, or needs manager review by applying three business rules in pure Python. The function must be testable without AI, files, database, or the system clock: everything it needs arrives as arguments.

## Functional requirements

**FR1: Meal limit by grade (FIN-001)**  
A claim passes if its amount is at or under the meal limit for the employee's grade (grade "1": ₹1,500; "2": ₹2,000; "3": ₹2,500). A claim over the limit goes to manager review. If the grade is empty or not on the rule card, the claim goes to manager review because we have no limit to check against.

**FR2: Deadline (FIN-003)**  
A claim passes if the expense date is at most 30 calendar days before today (30 days passes, 31 days fails). Dates are compared as `datetime.date` objects, never as strings, so the calculation is accurate across month and year boundaries. A claim past the deadline is refused with `decided_by` "FIN-003".

**FR3: Duplicate detection (FIN-008)**  
A claim is refused if the employee has already filed a claim with the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma " equals "CAFE AROMA". The function builds a set of normalized (vendor, date) pairs once from `earlier_claims`, so each duplicate check is a single O(1) lookup. A duplicate is refused with `decided_by` "FIN-008".

**FR4: Decision priority**  
The function checks the three rules in order: FIN-001, FIN-003, FIN-008. If a rule fails, that failure decides the claim. A duplicate claim that is also past the deadline is refused with `decided_by` "FIN-008" (the later check), not "FIN-003", because we process all checks but the first refusal wins. A claim passing all three rules is approved with `decided_by` "AUTO-001".

**FR5: Check reporting**  
The result always includes all three checks, each with `rule_id`, `name`, `checked` (a short description of what was compared), and `passed` (boolean). The `checked` string is factual and clear, for example "amount ₹2,600 against grade 3 limit ₹2,500" or "expense date 2026-11-01 is 38 days old (deadline: 30 days)".

## Guardrails

**What must never happen:**

1. **Automatic approval of an unclear case.** If the grade has no known limit, or the amount is over the limit, the claim goes to manager review, never to approval. The code chooses "manager_review" as the safe default whenever it cannot confirm that all rules pass.

2. **Approval of a duplicate or late claim.** FIN-003 and FIN-008 refusals always stand. The function does not approve a claim that fails these rules.

3. **Inconsistent vendor matching.** Duplicate detection uses a normalized form (uppercase, collapsed spaces) so "Cafe Aroma", "CAFE AROMA", and "cafe  aroma " are recognized as the same vendor. This prevents duplicate claims from slipping through due to formatting differences.

**How the code enforces these:**

- The function returns "approved" only if all three rule checks pass. Any other outcome is "refused" (for FIN-003 or FIN-008 failures) or "manager_review" (for FIN-001 failures or unknown grades).
- Vendor normalization happens with `" ".join(vendor.split()).upper()`, applied consistently to both the current claim and earlier claims.
- Date arithmetic uses `datetime.date` objects and calculates `(today - expense_date).days`, so the age is always correct.

## Testing

**Meal limit (FR1):**  
- `test_a_claim_that_passes_all_three_rules_is_approved`: amount ₹1,200, grade 3, limit ₹2,500 → approved.
- `test_exactly_at_the_meal_limit_passes`: amount ₹2,500, grade 3 → approved.
- `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`: amount ₹2,501, grade 3 → manager review.
- `test_the_limit_depends_on_the_grade`: amount ₹1,800, grade 1 (limit ₹1,500) → manager review; grade 2 (limit ₹2,000) → approved.
- `test_no_known_limit_for_the_grade_goes_to_the_manager`: empty grade → manager review.

**Deadline (FR2):**  
- `test_thirty_days_old_passes`: 30 days old → approved.
- `test_thirty_one_days_old_is_refused_by_fin_003`: 31 days old → refused, FIN-003.

**Duplicates (FR3, FR4):**  
- `test_a_duplicate_is_refused_by_fin_008`: earlier claim with "CAFE AROMA" on 2026-12-07, new claim with "Cafe  Aroma " on same date → refused, FIN-008.
- `test_same_vendor_on_another_day_is_not_a_duplicate`: same vendor, different date → approved.
- `test_a_duplicate_wins_over_the_deadline`: duplicate claim also past deadline → refused, FIN-008 (not FIN-003).

**Check reporting (FR5):**  
- `test_each_check_says_what_was_compared`: every check has `checked` and `passed`.

**Integration test (success criteria #3):**  
- `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` → "Approved automatically (AUTO-001)".
