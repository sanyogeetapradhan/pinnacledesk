# Module 4 Execution Plan

## Files to change

### 1. `claim_rules.py`
Fill in the `decide_claim()` function that is currently a `NotImplementedError` stub. This is the only file that changes in this module.

The function will:
- Parse the expense_date string to a `datetime.date` object
- Build a set of normalized (vendor, date) pairs from `earlier_claims` for O(1) duplicate lookup
- Check the three rules in order: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate)
- Return a dictionary with `decision`, `decided_by`, and `checks`

## Tests that exist

All tests are already written and locked in `tests/test_module4.py`:
- `test_a_claim_that_passes_all_three_rules_is_approved`
- `test_exactly_at_the_meal_limit_passes`
- `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`
- `test_the_limit_depends_on_the_grade`
- `test_no_known_limit_for_the_grade_goes_to_the_manager`
- `test_thirty_days_old_passes`
- `test_thirty_one_days_old_is_refused_by_fin_003`
- `test_a_duplicate_is_refused_by_fin_008`
- `test_same_vendor_on_another_day_is_not_a_duplicate`
- `test_a_duplicate_wins_over_the_deadline`
- `test_each_check_says_what_was_compared`

These tests will verify every requirement. I will not add any extra tests.

## What I will not do

- **Not changing the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py` are all given and locked.
- **Not adding helper functions:** The logic is simple enough to fit in one function.
- **Not adding error handling for malformed inputs:** The function's contract (the docstring) specifies the input format. The tests provide well-formed data. If we needed validation later, that would be a separate module.
- **Not optimizing beyond the duplicate set:** The requirement already asks for a set-based lookup. No further optimization is needed for this module.

## Success criteria (from the module prompt)

After implementing `decide_claim()`:

1. `uv run pytest tests/test_module4.py` passes all 11 tests
2. `uv run pytest` passes all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)"
4. `uv run check.py` passes every line
