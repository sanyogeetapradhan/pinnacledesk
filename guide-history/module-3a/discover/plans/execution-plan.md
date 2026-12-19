# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Add an empty Pydantic model `GetMyExpenseClaimsInput` to enforce no inputs
- Add the `@mcp.tool()` decorated function `get_my_expense_claims`
- Read asker_id from `ctx.request_context.meta` using getattr
- Raise an error if asker_id is missing
- Read `data/expense_claims.csv` using csv.DictReader
- Filter claims where employee_id matches asker_id
- Sort by submitted_on descending (newest first)
- Return as JSON string
- Log the asker_id when called

**Why:** This is the only file that needs changes. The tool follows the pattern of `search_handbook` already in this file.

## Tests to Run

### Module-specific tests
1. `uv run pytest tests/test_module3a.py` - all 7 locked tests must pass
2. `uv run tools_check.py --as E017` - confirms E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` - confirms E012 sees only their claims in correct order

### System-wide validation
4. `uv run check.py` - all existing checks must still pass

## What Will Not Be Done

- **No changes to locked files**: `tests/test_module3a.py`, `mcp_runtime.py`, `data/expense_claims.csv`, `data/employees.csv` remain unchanged
- **No caching**: The tool reads the CSV fresh on each call
- **No claim filtering**: The tool returns all claims for the asker, not filtered by date, status, or category
- **No amount formatting**: Amounts are returned as-is from the CSV
- **No employee validation**: The tool doesn't check if asker_id exists in employees.csv; it just returns an empty list if no claims match
- **No additional fields**: The tool returns exactly the 8 fields from the CSV, nothing enriched from other sources
- **No new dependencies**: Uses only Python's standard library csv module and existing imports

## Work Estimate

This is one small unit of work: adding a single tool function to an existing MCP server, following an established pattern. The implementation is about 30 lines of code.
