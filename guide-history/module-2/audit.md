# Module 2 Audit Trail

## Start, 2026-12-18T15:53:53Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the G.U.I.D.E. workflow, existing code (build_index.py, handbook_search.py, handler.py, tests), the handbook structure, and the module checklist.

**Decision:** Moving to Requirements stage to ask clarifying questions before writing the requirements document.

## Requirements, 2026-12-18T16:17:39Z
**Student said:** "Answered"
**Done:** Reviewed answers (all A as recommended), wrote requirements.md covering goal, 3 functional requirements (parse, search, filter), 3 guardrails (no hallucinated sources, preserve infrastructure, consistent parsing), and testing strategy.
**Decision:** Requirements document created for student approval.

## Execution Plan, 2026-12-18T16:19:55Z
**Student said:** "proceed for execution"
**Done:** Requirements approved, now writing execution plan.
**Decision:** Creating execution plan with files to change, tests to write, and work not in scope.

## Code Generation Plan, 2026-12-18T16:21:33Z
**Student said:** "proceed to Gode Generation plan"
**Done:** Execution plan approved, now writing code generation plan.
**Decision:** Creating step-by-step code generation plan with checkboxes.

## Code and Test Run, 2026-12-18T16:23:09Z
**Student said:** "proceed with implementation"
**Done:** Code generation plan approved, now implementing the three functions.
**Decision:** Starting implementation with Phase 1 (parsing).

## Finish, 2026-12-18T16:31:55Z
**Student said:** "yes checked perfect"
**Done:** Student approved the implementation and test results, now finalizing with audit entry and preparing for commit.
**Decision:** Writing Finish entry in audit.md, updating guide-state.md, then running key check.

---

## Module 2 Complete - Summary

**What was built:**
- `split_into_rules()` in build_index.py - Parses handbook into 12 rules using regex
- `search()` in handbook_search.py - Semantic search with ChromaDB, returns scored passages
- `found_rule_ids()` in handbook_search.py - Filters reply citations to only real rule IDs

**How it works:**
The desk now implements Retrieval-Augmented Generation (RAG):
1. **Retrieve:** When a question comes in, `search()` embeds it and finds the 5 closest handbook passages using cosine similarity
2. **Augment:** handler.py adds those passages to the prompt sent to Gemini
3. **Generate:** Gemini answers based on the passages
4. **Validate:** `found_rule_ids()` filters the reply to show only rule IDs that the search actually found, preventing hallucinated sources like FIN-099

**Success criteria met:**
1. ✓ All 6 unit tests pass (1 live test skipped)
2. ✓ build_index.py outputs "Rules indexed: 12"
3. ✓ Meal limit query cites FIN-001 only
4. ✓ FIN-099 query shows no citations (hallucination prevented)
5. ✓ check.py passes all 8 checks

**Files changed:**
- build_index.py (added split_into_rules implementation)
- handbook_search.py (added search and found_rule_ids implementations)

**Key concepts learned:**
- **Embeddings:** Text converted to vectors that capture meaning, allowing semantic (not keyword) search
- **Cosine similarity:** Measures angle between vectors; score of 1 = identical meaning, 0 = unrelated
- **RAG guardrails:** Filtering prevents the AI from citing sources it didn't actually retrieve
