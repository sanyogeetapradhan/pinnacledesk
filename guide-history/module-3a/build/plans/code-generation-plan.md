# Code Generation Plan - Module 3a

## File: finnacle_mcp_server/server.py

### Step 1: Add the empty input model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] It inherits from `BaseModel` with no fields
- [x] Add a docstring explaining it enforces zero inputs

**Why:** This validates that the tool receives no arguments from the model, preventing the model from specifying an employee ID.

### Step 2: Import csv module
- [x] Add `import csv` to the imports section at the top
- [x] Add `from pathlib import Path` if not already present

**Why:** We need csv.DictReader to read the claims file, and Path to construct the file path.

### Step 3: Write the tool function signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Add comprehensive docstring for the AI model

**Why:** The decorator registers it as a tool. The docstring tells the model what it returns and that it takes no input.

### Step 4: Read and validate asker_id
- [x] Use `getattr(ctx.request_context.meta, "asker_id", None)` to get asker_id
- [x] Check if asker_id is None
- [x] If None, raise ValueError with message "Missing asker_id in request metadata"
- [x] Log the asker_id with `logger.info()`

**Why:** This enforces that calls must include who is asking in the metadata. Logging helps with debugging and audit trails.

### Step 5: Read and filter claims
- [x] Construct path to `data/expense_claims.csv` relative to project root
- [x] Open the CSV file with utf-8 encoding
- [x] Use `csv.DictReader` to read it
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Collect matching rows into a list

**Why:** DictReader gives us each row as a dictionary with field names from the header. Filtering ensures privacy isolation.

### Step 6: Sort claims newest first
- [x] Sort the list by `submitted_on` field in descending order
- [x] Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

**Why:** The requirement specifies newest first, and tests verify this order.

### Step 7: Return as JSON
- [x] Use `json.dumps()` with `ensure_ascii=False` to convert to JSON string
- [x] Return the JSON string

**Why:** MCP tools return strings. The runtime will parse this JSON for the caller.

## Verification After Implementation

After writing the code, I will:
1. Run `uv run pytest tests/test_module3a.py` and confirm all 7 tests pass
2. Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
3. Run `uv run tools_check.py --as E012` and verify only E012's claims appear in correct order
4. Run `uv run check.py` and confirm all checks pass
