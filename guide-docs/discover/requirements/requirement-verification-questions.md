# Requirements Verification Questions - Module 3a

## Question 1: Empty input schema enforcement
The tool must accept no inputs so the AI model cannot specify an employee. How should the Pydantic model enforce this?

**Options:**
- A. Create an empty BaseModel subclass with no fields (Recommended)
- B. Use `BaseModel` directly without subclassing
- C. Set `extra="forbid"` on a BaseModel with no fields
- D. Other (please describe)

**Recommendation:** Option A. An empty Pydantic model (e.g., `class GetMyExpenseClaimsInput(BaseModel): pass`) explicitly shows the tool accepts no arguments and validates that the arguments dictionary is empty.

[Answer]:A

---

## Question 2: Error message when asker_id is missing
When the tool is called without asker_id in the meta, what should the error message say?

**Options:**
- A. "Missing asker_id in request metadata" (Recommended)
- B. "Unauthorized access"
- C. "No employee ID provided"
- D. Other (please describe)

**Recommendation:** Option A. It's specific and helps with debugging. The test checks that "asker" appears in the error message (lowercase), and this meets that requirement.

[Answer]:A

---

## Question 3: Handling unknown employee IDs
When asker_id exists but doesn't match any employee in employees.csv, what should the tool return?

**Options:**
- A. Empty list (Recommended)
- B. Raise an error "Unknown employee"
- C. Return None
- D. Other (please describe)

**Recommendation:** Option A. The test `test_an_unknown_employee_gets_no_claims` expects an empty list. This is safer than raising an error, as the system can still function even if employee data is out of sync.

[Answer]:A

---

## Question 4: Reading CSV files
How should the tool read the expense_claims.csv file?

**Options:**
- A. Read it fresh on each call using csv.DictReader (Recommended)
- B. Load it once at server startup and cache it
- C. Use pandas to read it
- D. Other (please describe)

**Recommendation:** Option A. The file is small, calls are infrequent in a help desk, and reading fresh data ensures accuracy. The search_handbook tool uses a pre-built index, but that's because semantic search needs ChromaDB; CSV reading is simpler.

[Answer]:A

---

## Question 5: Sort order for claims
The requirement says "newest first". Which field should be used for sorting?

**Options:**
- A. submitted_on field, descending (Recommended)
- B. expense_date field, descending
- C. claim_id field, descending (assuming higher IDs are newer)
- D. Other (please describe)

**Recommendation:** Option A. The submitted_on field captures when the claim was filed, which is what "newest" means in a help desk context. The test checks that E012's claims come back as EXP-0031 then EXP-0027, and EXP-0031 has submitted_on 2026-12-02 while EXP-0027 has 2026-11-21.

[Answer]:A

---

## Assumptions

1. **CSV location**: The expense_claims.csv file is in `data/expense_claims.csv` relative to the project root.

2. **Field names match CSV headers exactly**: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

3. **All claims have all fields**: The CSV has no missing values in required columns.

4. **Amount field**: The CSV contains numeric values (possibly with decimals) representing rupees. The tool returns them as-is without formatting.

5. **Date format**: The CSV uses YYYY-MM-DD format for dates, which matches the test expectation.

6. **Logging**: The tool will log the asker_id when called, following the pattern in search_handbook.

7. **Context parameter**: The tool will accept `ctx: Context` to access request metadata, just like search_handbook does.
