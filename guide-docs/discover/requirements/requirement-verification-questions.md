# Module 4: Requirements verification questions

## Questions

### Question 1: When exactly is a date "30 days old"?
If today is 2026-12-09 and an expense is dated 2026-11-09, that's exactly 30 days. Does that pass or fail?

A. It passes (30 days or fewer is fine)  
B. It fails (expenses must be under 30 days old)  
C. Other (please describe)

**Recommended: A** — The docstring says "30 days passes, 31 fails", and the test `test_thirty_days_old_passes` confirms it.

[Answer]:A

---

### Question 2: If two rules fail, which decided_by do we return?
For example, a duplicate claim that's also past the deadline.

A. FIN-008 (duplicate always wins)  
B. FIN-003 (deadline always wins)  
C. The first one that fails in the order we check them  
D. Other (please describe)

**Recommended: C** — The test `test_a_duplicate_wins_over_the_deadline` says FIN-008 wins, which means we check in order (FIN-001, FIN-003, FIN-008) and the first refusal stands. This makes sense: if something fails, we can stop checking and return that reason.

[Answer]:C

---

### Question 3: When we normalize vendor names, what exactly counts as "extra spaces"?
"Cafe  Aroma " (two spaces inside, one at the end) should match "CAFE AROMA".

A. Strip leading/trailing spaces, then collapse multiple spaces to one  
B. Remove all spaces completely  
C. Other (please describe)

**Recommended: A** — The test shows `"Cafe  Aroma "` matching `"CAFE AROMA"`. Collapsing spaces is safer than removing them: "Cafe Aroma" and "CafeAroma" are different vendors.

[Answer]:A

---

### Question 4: What if the grade string is not empty but also not in the meal_limit dictionary?
For example, grade is "X" or "trainee" but the rule card only has "1", "2", "3".

A. Treat it like an empty grade: manager review  
B. Refuse the claim  
C. Other (please describe)

**Recommended: A** — The test `test_no_known_limit_for_the_grade_goes_to_the_manager` checks an empty grade and expects manager review. An unknown grade is the same situation: we can't decide it in code.

[Answer]:A

---

### Question 5: How should each check describe what it compared?
The test says `check["checked"]` must be a truthy string. What level of detail?

A. Brief: "amount ₹2600 against limit ₹2500"  
B. Full sentence: "The employee's claim of ₹2600 is compared against their grade 3 meal limit of ₹2500"  
C. Keep it short and factual, whatever makes the check clear  
D. Other (please describe)

**Recommended: C** — The student reviews these messages. Clear and short is better than wordy.

[Answer]:C

---

### Question 6: When all checks pass, do we still report all three in the checks list?
Or only the ones that failed?

A. Report all three checks every time  
B. Report only the checks that failed  
C. Other (please describe)

**Recommended: A** — The test `test_a_claim_that_passes_all_three_rules_is_approved` asserts three checks in the result, and the test `test_each_check_says_what_was_compared` loops over all checks. The result always shows what was decided and why.

[Answer]:A

---

## Assumptions

1. **The employee's grade arrives as a string** (`"1"`, `"2"`, `"3"`, or `""`), not a number, because that's what the CSV and `claim_decision.py` provide.

2. **The expense_date in the claim is a string in YYYY-MM-DD format**, which we parse to a date object for comparison. The test file uses strings like `"2026-12-07"` in the test claims.

3. **Earlier claims already have expense_date as a string**, also in YYYY-MM-DD format, since they come from the same database.

4. **A claim with amount exactly at the limit passes FIN-001**, as confirmed by `test_exactly_at_the_meal_limit_passes`.

5. **We build the duplicate set once at the start**, before checking the current claim, so the lookup is fast (O(1)) even with many earlier claims.

6. **Vendor normalization happens by converting to uppercase and collapsing whitespace**, using something like `" ".join(vendor.split()).upper()`. This handles leading, trailing, and multiple internal spaces.
