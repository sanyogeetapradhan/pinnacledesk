# Requirement verification questions — Module 1

These questions are about the small gaps the prompt does not fully close.
Mark your answer on the `[Answer]:` line under each one.

---

## Q1 — What counts as a "failure" that should be retried?

The prompt says to retry when Gemini "is busy". The tenacity decorator will catch
any exception that the generate_content call raises (network errors, 5xx responses,
rate-limit errors, etc.). The test file raises `RuntimeError` to simulate failures,
and the production Gemini SDK raises its own exception types.

**Options:**

A. Retry on **any** exception the SDK raises (simplest; catches everything including real bugs).
B. Retry only on specific Gemini exceptions like `google.api_core.exceptions.ServiceUnavailable` (narrow; misses other transient errors).
C. Retry on any exception **except** `KeyboardInterrupt` and `SystemExit` (safe and wide).
D. Other (please describe).

**Recommended:** A — the tests use `RuntimeError`, so tenacity must catch any exception. The three-attempt limit keeps things bounded either way.

[Answer]:A

---

## Q2 — Should the duration include just the successful call, or all retry time?

The docstring says "the seconds the call took, including any retries".

**Options:**

A. Time the whole block from first attempt to final result or raise (includes wait time between retries).
B. Time only the last successful call.
C. Other (please describe).

**Recommended:** A — the docstring is explicit about "including any retries", and that is what the test checks (it only checks `>= 0`, so either works, but A matches the description).

[Answer]: A

---

## Q3 — What should `reply` be if Gemini returns no text?

The docstring says return `""` if there is none. The normal path will always have text, but a guard is needed.

**Options:**

A. Return `""` exactly as the docstring says.
B. Return `None`.
C. Other (please describe).

**Recommended:** A — matches the docstring and keeps `handler.py` simple (it just prints the string).

[Answer]:A

---

## Assumptions I am making

1. **`MODEL_NAME = "gemini-3.5-flash-lite"`** is the correct model identifier. The prompt says not to edit it; I will leave it as given.
2. **The `@traceable` decorator** expects the return dict to have the key `"usage_metadata"` with sub-keys `"input_tokens"`, `"output_tokens"`, `"total_tokens"` (confirmed by reading `handler.py`).
3. **tenacity is already installed** — it is listed in `pyproject.toml` dependencies.
4. **The retry wrapper goes _inside_ `call_gemini()`** using a nested helper, so that `@traceable` on the outer function sees one span covering all attempts, and the retry logic can still raise `GeminiAPIError` at the end. (An alternative is to put `@retry` directly on `call_gemini`, but that would re-enter the `@traceable` span on each retry, which is not what LangSmith expects for a single AI call.)
5. **No changes to any given file** — only `gemini_client.py` body, plus an optional extra test file.
