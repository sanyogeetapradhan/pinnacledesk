# Execution plan — Module 1

## Files to change

1. **`gemini_client.py`** — Fill the body of `call_gemini(message_text, system_instruction)`.

That's it. No other file changes.

## Tests to run

1. **`uv run pytest tests/test_module1.py`** — All tests must pass (the live test will be skipped unless `RUN_LIVE=1`).
2. **`uv run ask.py "What is FinnacleDesk?" --as E012`** — Must print a reply with real token counts in the usage section.
3. **`uv run check.py`** — Every line must PASS.

## What I will not do

- I will not change any given file: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py`.
- I will not remove or alter the `@traceable` decorator, `MODEL_NAME`, `GeminiAPIError`, or any imports in `gemini_client.py`.
- I will not add extra features beyond the requirements (like caching, logging the full request, or handling images). Those are out of scope for Module 1.
- I will not create an extra test file (the locked tests are sufficient).
