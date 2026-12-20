# Execution Plan: Module 5

## Files to Change

### `links.py`
The only file that changes in this module. I will implement four functions in order:

1. **`sign(payload: str, key: bytes) -> str`**
   - Import `hmac` and `hashlib` at the top of the file
   - Encode the payload as UTF-8 bytes
   - Create HMAC-SHA256 hash using the key
   - Return the hash as 64 lowercase hexadecimal characters

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Build the payload by joining claim_id, decision, and expires_at with dots
   - Call `sign()` to generate the signature
   - Return the payload with the signature appended (four dot-separated parts)

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Import `re` for pattern matching at the top of the file
   - Split the token by dots and verify it has exactly four parts
   - Validate claim_id matches pattern `EXP-\d+`
   - Validate decision is "approve" or "reject"
   - Validate expiry is all digits
   - Validate signature is exactly 64 hexadecimal characters
   - If any validation fails, return `("invalid", "", "")`
   - Reconstruct the payload from the first three parts
   - Compute the expected signature using `sign()`
   - Compare signatures using `hmac.compare_digest()` (never `==`)
   - If signatures don't match, return `("invalid", "", "")`
   - Check if `now >= expiry`; if so, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
   - Use parameters: `(new_status, "manager", claim_id)`
   - Get the row count from `cursor.rowcount`
   - Return `True` if row count is 1 (first click), `False` if 0 (already decided)
   - Do not commit; the caller manages the transaction

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** - Run the locked module tests first to verify each function works correctly in isolation
2. **`uv run pytest`** - Run all tests to ensure no regression in earlier modules
3. **`uv run approvals.py list`** - Verify the system can generate links for a waiting claim (requires RC-10 filed as E013 if no claims are waiting)
4. **`uv run approvals.py decide "<approve_link>"`** - Test the first click records the decision
5. **Run the same decide command again** - Verify the second click changes nothing
6. **`uv run check.py`** - Verify code quality standards

## What I Will Not Do

- Change any file other than `links.py`
- Modify the locked test file `tests/test_module5.py`
- Add logging or error messages inside the four functions (the caller handles that)
- Modify `approvals.py`, `approval_pages.py`, or any other given files
- Commit the secret key in `data/approval.key` (it's already in `.gitignore`)
- Create additional token formats or decision types beyond what's specified
- Add database schema changes or new tables
- Build web UI changes or additional manager pages

## Order of Work

**Phase 1: Implement functions**
1. Add imports (`hmac`, `hashlib`, `re`) to `links.py`
2. Implement `sign()` - the foundation for all token operations
3. Implement `make_token()` - builds on `sign()`
4. Implement `check_token()` - the most complex function with multiple validations
5. Implement `record_decision()` - the database operation

**Phase 2: Verify**
1. Run module tests to catch any implementation errors
2. Run full test suite to ensure no regressions
3. Test the approval workflow end-to-end using the CLI commands
4. Run code quality checks

This is one unit of work: implementing four related security functions that work together to create a tamper-proof approval system.
