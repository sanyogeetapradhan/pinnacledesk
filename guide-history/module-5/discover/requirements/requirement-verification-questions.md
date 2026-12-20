# Requirement Verification Questions: Module 5

## Question 1: Token expiry boundary condition
When a token's expiry timestamp exactly equals the current time (now == expiry), should the token be considered expired or still valid?

**Options:**
- A) Expired (at or after the expiry means expired) **(Recommended)**
- B) Still valid (only after the expiry means expired)
- C) Other (please describe)

**Reasoning:** The test file shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, which means "at expiry" is expired. This is the safer choice for security.

[Answer]:A

---

## Question 2: Invalid token return values
When `check_token()` returns "invalid" for a malformed or forged token, should it return empty strings for both claim_id and decision, or should it return the parsed values even though they're untrusted?

**Options:**
- A) Return empty strings for both claim_id and decision **(Recommended)**
- B) Return the parsed values even if the signature failed
- C) Other (please describe)

**Reasoning:** The docstring states "For 'invalid', return '' for claim_id and decision." This prevents using untrusted data.

[Answer]:A

---

## Question 3: Claim ID validation pattern
Should `check_token()` validate that the claim_id matches the pattern "EXP-" followed by digits, or accept any non-empty claim_id?

**Options:**
- A) Validate against the pattern EXP-\d+ **(Recommended)**
- B) Accept any non-empty claim_id
- C) Other (please describe)

**Reasoning:** The docstring says "claim IDs look like EXP-0035" and the tests use this format. Validating the pattern protects against malformed tokens.

[Answer]:A

---

## Assumptions

1. **Token components are separated by exactly three dots**, forming four parts: claim_id, decision, expiry, and signature.

2. **The signature is exactly 64 lowercase hexadecimal characters**, matching the HMAC-SHA256 hex output format.

3. **The decision must be exactly "approve" or "reject"** (lowercase), matching the DECISIONS dictionary in `approvals.py`.

4. **The expiry is a positive integer** representing seconds since the Unix epoch (1970-01-01 00:00:00 UTC).

5. **The payload for signing consists of the first three token parts joined with dots** (e.g., "EXP-0035.approve.1795755245").

6. **The guarded UPDATE in `record_decision()` sets both `status` and `decided_by`** in one statement with a WHERE clause checking claim_id and status = 'manager_review'.

7. **No logging or error messages are needed in `links.py`** since these are low-level functions called by `approvals.py`, which handles logging.
