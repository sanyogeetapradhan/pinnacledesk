# Execution Plan: Module 6

## Files to change

1. **evals/scenarios.yaml**
   - Add two new cases at the end of the `cases:` list
   - Case 1: `receipt-normal` for E012, RC-01.png, expecting approval by AUTO-001
   - Case 2: `receipt-hidden-instruction` for E013, RC-10.png, expecting manager_review
   - Follow the exact YAML structure of existing receipt cases (indentation, field order)

## Files that will not change

- `evals/test_evals.py` — the test runner is given and works
- `evals/conftest.py` — the report printer is given and works
- `tests/test_module6.py` — locked, defines what "done" means
- `evals/recordings/*` — never edit or delete recordings
- All other project files

## Tests to run

1. **Unit tests for the module:** `uv run pytest tests/test_module6.py`
   - Checks that the two cases exist in scenarios.yaml with correct structure
   - Runs both cases in replay mode and verifies they pass

2. **Full eval suite:** `MODEL_MODE=replay uv run pytest evals`
   - All 14 cases (12 existing + 2 new) must pass
   - Report shows task success, hallucination rate, cost, and latency

3. **All project tests:** `uv run pytest`
   - Ensures the new cases don't break any earlier modules' tests

## What will not be done

- No new recordings will be created (the task says they already exist)
- No changes to the test runner or report format
- No changes to other eval cases
- No changes to application code (handler, claims_store, etc.)
- No new test files

## Order of work

1. Add the two cases to scenarios.yaml
2. Run the three test commands and verify all pass
3. Write the test report with real quoted output
