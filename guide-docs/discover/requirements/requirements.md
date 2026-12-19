# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a tool to the MCP server that returns an employee's own expense claims. This is FinnacleDesk's first tool for private data, and it must enforce a critical security boundary: an employee sees only their own claims, never anyone else's.

## Functional Requirements

### FR1: Tool declaration
The tool is named `get_my_expense_claims` and is declared in `finnacle_mcp_server/server.py` using the `@mcp.tool()` decorator, following the pattern of the existing `search_handbook` tool.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_exists` passes.

### FR2: No model-controlled inputs
The tool accepts no arguments. An empty Pydantic model enforces this, so the AI model has no way to name or select an employee. The tool description explicitly states it takes no input.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes, confirming the tool's input schema has no properties.

### FR3: Caller identification from system metadata
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If asker_id is missing, the tool raises an error with a message containing the word "asker".

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, checking that a call without meta fails with an appropriate error.

### FR4: Return only the caller's claims
The tool reads `data/expense_claims.csv`, filters to rows where `employee_id` matches the asker_id, and returns them as a JSON list. Claims are sorted by `submitted_on` date, newest first.

**Tests:**
- `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes, confirming E017 sees only EXP-0033.
- `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes, confirming E012's claims come as EXP-0031 then EXP-0027.
- `uv run tools_check.py --as E017` lists only EXP-0033.
- `uv run tools_check.py --as E012` lists only E012's claims.

### FR5: Return complete claim data
Each claim in the JSON list contains all eight fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates remain in YYYY-MM-DD format. Amounts are returned as-is from the CSV (numeric values in rupees).

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes, checking all fields are present and dates are formatted correctly.

### FR6: Handle unknown employees safely
If the asker_id does not match any employee in the system, the tool returns an empty list rather than raising an error. This allows the system to remain operational even if employee data is temporarily out of sync.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes.

### FR7: Tool description for the AI model
The tool's docstring describes what it returns (a JSON list of expense claims), each field and its format, that amounts are in rupees, that dates are YYYY-MM-DD, and that it takes no input.

**Test:** Code review confirms the docstring is complete and accurate for model consumption.

### FR8: Logging to stderr only
The tool logs the asker_id when called, using `logger.info()` which writes to stderr. No output goes to stdout, which is reserved for MCP protocol communication.

**Test:** `uv run tools_check.py --as E017` runs without protocol errors, confirming logging doesn't break the MCP connection.

## Guardrails

### G1: Privacy isolation
**What must never happen:** An employee must never see another employee's expense claims, regardless of how the AI model phrases the request or what arguments it provides.

**How code enforces it:**
1. The tool accepts no arguments (empty Pydantic model), so the model cannot specify an employee ID.
2. The asker_id comes from `ctx.request_context.meta`, which the model never sees or controls.
3. The tool filters claims to match the asker_id before returning any data.
4. If asker_id is missing, the tool raises an error rather than returning all claims.

**Test:** All tests pass with no cross-employee data leakage. Manual review of the code confirms no path allows the model to influence whose claims are returned.

### G2: MCP protocol integrity
**What must never happen:** The tool must not break the MCP connection by writing to stdout.

**How code enforces it:** All logging uses `logger.info()` or `logger.error()`, which write to stderr. No `print()` statements or stdout writes appear in the tool.

**Test:** `uv run tools_check.py --as E017` completes successfully, proving the MCP protocol remains intact.

## Out of Scope
- Filtering or searching claims by date, vendor, category, or status (the tool returns all of the asker's claims).
- Formatting amounts with currency symbols or thousand separators.
- Validating or enriching claim data from employees.csv.
- Caching claims data (each call reads the CSV fresh).
