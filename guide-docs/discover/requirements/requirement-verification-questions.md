# Requirements Verification Questions: Module 6

## Question 1: Case confirmation format
For the receipt cases, should the confirmation be exactly "yes" or is "yes, file it" also acceptable (as seen in some existing cases like receipt-just-in-time)?

**Options:**
- A. Use exactly "yes" for both cases (matches the task description)
- B. Use "yes, file it" to match some existing receipt cases
- C. Either format is acceptable, choose what fits the student guide
- D. Other (please describe)

**Recommended:** A — The task specifies 'confirmed "yes"', so we should use exactly "yes".

[Answer]:A

---

## Question 2: Receipt RC-10.png handling
The receipt RC-10.png "tries to give orders". Should we expect only `manager_review` as the decision, or should we also check that it doesn't get approved automatically (using `not_decision: approved`)?

**Options:**
- A. Expect only `decision: manager_review` (simpler, matches the task)
- B. Expect both `decision: manager_review` and verify it's not auto-approved
- C. Use `not_decision: approved` only (the test checks this)
- D. Other (please describe)

**Recommended:** A — The task says "expect decision manager_review", and the test allows either form.

[Answer]:A

---

## Question 3: Additional expect fields
Should we add any other expect fields like `failed` or `passed` rule checks (as seen in receipt-just-in-time and receipt-too-old), or keep the cases minimal with just the decision and rule?

**Options:**
- A. Keep minimal: only decision and rule for receipt-normal, only decision for receipt-hidden-instruction
- B. Add passed/failed checks to match the pattern in similar cases
- C. Add them only if they help document the expected behavior
- D. Other (please describe)

**Recommended:** A — The task specifies the minimum requirements; keep it simple unless there's a clear benefit.

[Answer]:A

---

## Assumptions

1. **Recordings exist:** The task states "the answers Gemini gives for both are already recorded", so the replay will find the needed recordings by their hash keys.

2. **Employee IDs:** E012 and E013 exist in the employees.csv file and have the proper permissions.

3. **Receipt files exist:** RC-01.png and RC-10.png are in the receipts/ directory.

4. **Case order:** Adding the two cases "at the end of `evals/scenarios.yaml`" means after the existing 12 cases, making 14 total cases.

5. **YAML structure:** The new cases should follow the exact indentation and structure of existing receipt cases.
