# Test Report - Module 3a

## Module Tests: `uv run pytest tests/test_module3a.py`

**Result:** All 7 tests passed

```
============================= 7 passed in 16.23s ==============================
```

**Tests verified:**
1. The tool exists in the MCP server
2. An employee sees only their own claims (E017 sees only EXP-0033)
3. Claims come newest first (E012's claims: EXP-0031, then EXP-0027)
4. Each claim has all 8 described fields with correct format
5. The tool takes no inputs (empty input schema)
6. A call with no asker is refused with appropriate error
7. An unknown employee gets an empty list

## Tools Check: E017

**Command:** `uv run tools_check.py --as E017`

**Result:** E017 sees exactly 1 claim (EXP-0033), their own

```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": "4200",
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Privacy verified:** No claims from other employees appear.

## Tools Check: E012

**Command:** `uv run tools_check.py --as E012`

**Result:** E012 sees exactly 2 claims (EXP-0031, EXP-0027), newest first

```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": "1840",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": "420",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Sort order verified:** EXP-0031 (submitted 2026-12-02) comes before EXP-0027 (submitted 2026-11-21).

## System Check: `uv run check.py`

**Result:** All 8 checks passed

```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks verified:**
- All .env settings have values
- GET / returns the chat page
- GET /api/employees returns staff list
- POST /api/chat returns reply, steps, usage
- Gemini answers test question
- LangSmith tracing is configured
- handle() returns a reply
- Handbook index exists

## Implementation Summary

**What was built:**
- Added `GetMyExpenseClaimsInput` empty Pydantic model to enforce zero inputs
- Added `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`
- Tool reads asker_id from `ctx.request_context.meta` using getattr
- Tool reads and filters `data/expense_claims.csv` by employee_id
- Tool sorts claims by submitted_on descending (newest first)
- Tool returns JSON list with all 8 claim fields
- Tool raises error if asker_id is missing
- Tool logs to stderr only (no stdout writes)

**Files changed:**
- `finnacle_mcp_server/server.py` (added 2 imports, 1 model class, 1 tool function)

**Lines added:** Approximately 50 lines (including docstrings and comments)

**Privacy enforcement verified:** The model has no way to specify an employee ID. The tool only returns the caller's own claims.
