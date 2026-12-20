# Requirements: Module 5 - Signed Links and First Click Wins

## Goal
Implement four security functions in `links.py` that enable the manager to approve or reject claims through signed, time-limited links where only the first decision is recorded.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign()` function creates a cryptographic signature of a payload using HMAC-SHA256.

**Input:** A payload string and a secret key (bytes)  
**Output:** 64 lowercase hexadecimal characters representing the HMAC-SHA256 hash  
**Testing:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature matches the expected hash, differs for different payloads or keys, and contains only hex characters.

### FR2: Token Creation
The `make_token()` function assembles a signed token in the format `claim_id.decision.expires_at.signature`.

**Input:** Claim ID (e.g., "EXP-0035"), decision ("approve" or "reject"), expiry timestamp (Unix seconds), and secret key  
**Output:** A complete token string with four dot-separated parts  
**Testing:** `test_a_good_link_works()` confirms the token has the correct structure and validates successfully.

### FR3: Token Validation
The `check_token()` function verifies a token's format, signature, and expiry status.

**Input:** Token string, secret key, current time (Unix seconds)  
**Output:** Tuple of (outcome, claim_id, decision) where outcome is "ok", "invalid", or "expired"  
**Validation rules:**
- Claim ID matches pattern EXP-\d+
- Decision is exactly "approve" or "reject"
- Expiry is numeric digits only
- Signature is exactly 64 hexadecimal characters
- Signature matches HMAC-SHA256 of first three token parts
- Current time is before the expiry (at or after expiry means expired)

**Testing:** Multiple tests verify rejection of altered tokens, wrong keys, bad formats, and expired links. Timing-safe comparison with `hmac.compare_digest()` prevents timing attacks.

### FR4: First Click Wins Decision Recording
The `record_decision()` function updates the claim status only if it's still waiting, using one atomic database operation.

**Input:** Database connection, claim ID, new status ("approved" or "rejected")  
**Output:** Boolean (True if this was the first click, False if already decided)  
**Implementation:** One UPDATE statement with WHERE clause checking both `claim_id = ?` AND `status = 'manager_review'`. The row count determines whether the update happened.  
**Testing:** Tests confirm the first click records the decision, the second click changes nothing (even with opposite decision), and claims not in "manager_review" status are never changed.

## Guardrails

### G1: Signature Forgery Protection
**Risk:** An attacker alters a token (changing claim ID, decision, or expiry) and uses it without the secret key.  
**Enforcement:** The signature covers the first three token parts. Any change breaks the signature. `check_token()` recomputes the HMAC and compares with `hmac.compare_digest()` to prevent timing attacks that could leak signature bytes.  
**Testing:** `test_a_changed_letter_is_refused()` and `test_a_link_signed_with_another_key_is_refused()` verify that any alteration or wrong key results in "invalid".

### G2: Link Expiry Enforcement
**Risk:** A link is used after its intended validity period.  
**Enforcement:** Every token includes an expiry timestamp. `check_token()` returns "expired" when current time >= expiry.  
**Testing:** `test_an_expired_link_is_refused()` confirms expired links return "expired" with the claim_id and decision (for logging) but are not honored by `approvals.decide()`.

### G3: Race Condition Protection (First Click Wins)
**Risk:** Two clicks (or one Approve and one Reject) arrive at the same moment and both succeed, creating inconsistent state.  
**Enforcement:** `record_decision()` uses one guarded UPDATE with a WHERE clause that includes `status = 'manager_review'`. Only one click can change the row from that status. The function returns the row count as a boolean: True means this click won, False means someone else already decided. The function does not commit; `approvals.py` manages the transaction boundary.  
**Testing:** `test_a_second_click_changes_nothing()` verifies the second click returns False and leaves the status unchanged.

### G4: Key Confidentiality
**Risk:** The secret key is exposed through logging, error messages, or version control.  
**Enforcement:** `links.py` receives the key as a parameter but never stores, prints, or logs it. The key lives only in `approvals.py` and `data/approval.key` (already in `.gitignore`).  
**Testing:** Manual inspection confirms no key-related output. The Finish checklist includes a key search on staged files.

## Test Coverage Summary

All requirements are covered by the locked test file `tests/test_module5.py`:
- Signature correctness and uniqueness
- Token assembly and validation
- Altered token rejection (signature, claim, decision, expiry)
- Wrong key rejection
- Malformed token rejection
- Expiry enforcement at boundary
- First click records decision
- Second click changes nothing
- Non-waiting claims are never changed

**Word count:** ~700 words
