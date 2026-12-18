# Code generation plan — Module 1

## Steps

- [x] Replace the body of `call_gemini()` in `gemini_client.py` with the implementation:
  - [x] Start a timer (save `time.time()` at the beginning).
  - [x] Define a nested helper function decorated with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` from tenacity.
  - [x] Inside the helper: create the client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
  - [x] Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
  - [x] Return the response from the helper.
  - [x] Wrap the helper call in a try/except: if it raises after 3 attempts, catch the exception and raise `GeminiAPIError("Gemini unavailable after 3 attempts")`.
  - [x] Extract the answer text: `response.text` if it exists, else `""`.
  - [x] Read the token counts from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`.
  - [x] Stop the timer and calculate duration: `time.time() - start_time`.
  - [x] Return the dict with `reply`, `usage_metadata` (with `input_tokens`, `output_tokens`, `total_tokens`), and `duration`.

- [x] Run `uv run pytest tests/test_module1.py` and confirm all tests pass (live test skipped).

- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` and confirm it prints a reply with real token counts.

- [x] Run `uv run check.py` and confirm every line is PASS.
