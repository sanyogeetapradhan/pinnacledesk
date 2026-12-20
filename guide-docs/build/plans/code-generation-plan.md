# Code Generation Plan: Module 5

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py`
- [x] Keep existing `import sqlite3`

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string to UTF-8 bytes: `payload.encode("utf-8")`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest (lowercase): `.hexdigest()`

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Generate the signature: `signature = sign(payload, key)`
- [x] Return the complete token: `f"{payload}.{signature}"`

## Step 4: Implement check_token() - Part A: Format validation
- [x] Remove the `raise NotImplementedError` line
- [x] Split token by dots: `parts = token.split(".")`
- [x] Check if exactly 4 parts exist; if not, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id matches `^EXP-\d+$` using `re.match()`; if not, return `("invalid", "", "")`
- [x] Validate decision is exactly "approve" or "reject"; if not, return `("invalid", "", "")`
- [x] Validate expiry_str is all digits using `.isdigit()`; if not, return `("invalid", "", "")`
- [x] Validate signature is exactly 64 characters and all hexadecimal using `len()` and character check; if not, return `("invalid", "", "")`

## Step 5: Implement check_token() - Part B: Signature verification
- [x] Reconstruct the payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(signature, expected_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 6: Implement check_token() - Part C: Expiry check
- [x] Convert expiry_str to integer: `expiry = int(expiry_str)`
- [x] Check if `now >= expiry`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If not expired, return `("ok", claim_id, decision)`

## Step 7: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Write the SQL: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
- [x] Execute with parameters: `cursor = conn.execute(sql, (new_status, "manager", claim_id))`
- [x] Get the row count: `cursor.rowcount`
- [x] Return `True` if rowcount is 1, else `False`

## Step 8: Verify implementation
- [x] Run `uv run pytest tests/test_module5.py` to test the four functions
- [x] Run `uv run pytest` to verify no regressions
- [x] Run `uv run approvals.py list` to check link generation
- [x] Run `uv run approvals.py decide "<approve_link>"` twice to test first-click-wins
- [x] Run `uv run check.py` to verify code quality
