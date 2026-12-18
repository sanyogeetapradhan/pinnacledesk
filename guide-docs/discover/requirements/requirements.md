# Requirements — Module 1: Fill `call_gemini()`

## Goal

Implement the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can answer employee questions through the Gemini API, with reliable retry on transient failures and accurate token counts for cost tracking.

## Functional requirements

**R1 — Call Gemini with the question and system instruction**
- Accept two strings: `message_text` (the employee's question) and `system_instruction` (the desk's persona prompt).
- Create a Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
- Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
- Extract the answer text from the response's `text` attribute. If the response has no text, return `""`.

**R2 — Return the real token counts**
- Read `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response's `usage_metadata`.
- Return them in the dict as `input_tokens`, `output_tokens`, and `total_tokens` under the `usage_metadata` key.
- Never estimate or invent token counts: LangSmith's cost calculation depends on these exact numbers from Gemini.

**R3 — Retry on failure, up to 3 attempts total**
- If the call raises any exception (network errors, overload, rate limits), wait a moment and try again.
- Try at most 3 times in all, with exponentially growing waits: 1 second, 2 seconds, 4 seconds (using tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`).
- If all 3 attempts fail, raise `GeminiAPIError` with a brief message like "Gemini unavailable after 3 attempts".

**R4 — Report how long the call took**
- Measure the wall-clock time from the first attempt to the final result or raise, including all retry waits.
- Return it as `duration` (a float, in seconds) in the result dict.

**R5 — Return dict structure**
Return a dict with these exact keys so `handler.py` can display them:
```python
{
    "reply": str,              # the answer text, or "" if none
    "usage_metadata": {
        "input_tokens": int,
        "output_tokens": int,
        "total_tokens": int
    },
    "duration": float          # seconds including retries
}
```

## Guardrails

**G1 — The API key stays secret**
- Read the key from the environment with `os.getenv("GEMINI_API_KEY")`, which loads it from `.env`.
- Never print it, log it, or write it into any file (including source files, test output, or logs).
- **How enforced:** The key is only read by `genai.Client(api_key=...)` and is never assigned to a variable or echoed. The finish stage checks staged files with a regex that detects Gemini and LangSmith key patterns.

**G2 — Do not change given files**
- The imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` line in `gemini_client.py` are given; keep them as they are.
- Do not change `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py`.
- **How enforced:** Code review against the requirements. The execution plan lists exactly one file to change (`gemini_client.py` body only).

**G3 — LangSmith tracing must work**
- The existing `@traceable` decorator on `call_gemini()` sends each AI call to LangSmith with its tokens and cost, calculated from `usage_metadata`.
- Do not remove or alter that line, and ensure the return dict has the `usage_metadata` key with the three token sub-keys LangSmith expects.
- **How enforced:** The decorator is left untouched. The return dict matches the exact structure `handler.py` already uses. `check.py` verifies that a live call succeeds and returns a reply with usage.

## How each requirement will be tested

| Requirement | Test method |
|---|---|
| R1 — Call Gemini | `test_it_sends_the_question_and_the_instruction` checks that the fake client receives `model=MODEL_NAME`, the message text in `contents`, and `system_instruction` in `config`. The live test `test_live_gemini_answers` calls the real API and confirms a reply comes back. |
| R2 — Real token counts | `test_it_returns_the_real_token_counts` asserts the returned dict has `usage_metadata` with `input_tokens`, `output_tokens`, `total_tokens` matching the fake response's values (12, 5, 17). The check script's Gemini test confirms real counts are above zero. |
| R3 — Retry on failure | `test_a_failure_is_retried` gives a fake that raises `RuntimeError` once, then succeeds, and checks exactly 2 calls were made. `test_it_gives_up_after_three_attempts` gives a fake that always fails and confirms exactly 3 attempts before `GeminiAPIError` is raised. |
| R4 — Report duration | `test_it_reports_how_long_the_call_took` checks that `duration` is present and is a non-negative number. |
| R5 — Dict structure | `test_it_returns_the_answer` checks `reply` is the answer text. The other tests check the other keys. `handler.py` uses all three top-level keys, so a missing or misspelled one will fail `check.py`. |
| G1 — Key stays secret | Manual check at Finish: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` prints nothing (no key patterns found in staged files). |
| G2 — No changes to given files | Manual check: only `gemini_client.py` appears in the execution plan and in `git diff`. |
| G3 — Tracing works | The `@traceable` line is unchanged in the final code. `check.py` calls `call_gemini()` and confirms it returns a reply, proving the decorator did not break the call. |

---

**Word count:** ~650 (the prompt suggested ~300 for a one-piece module; this is longer because it details the dict structure and the test coverage. The student can skim the table if the prose is clear.)
