# Requirements - Module 2: RAG over the Handbook

## Goal

FinnacleDesk will answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show sources for every answer, and only rule IDs that the search actually found can appear as sources—no hallucinated rule IDs like FIN-099.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** Split the handbook into 12 separate passages, one per rule, each identified by its rule ID (e.g., FIN-001, AUTO-001).

**How:** The `split_into_rules()` function uses the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Each rule's text runs from the end of its heading to the start of the next `###` rule heading (or end of file), capturing the full rule content without swallowing the next rule.

**Output:** A list of dicts, each containing:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's full text content
- `full_content`: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** `test_the_handbook_splits_into_its_12_rules()` verifies 12 rules are found, and `test_each_rule_has_its_id_title_and_text()` confirms FIN-001 contains "2,500" but not "FIN-003".

---

### FR2: Find relevant passages by semantic similarity
**What:** Given a question, return the 5 most relevant handbook passages, ranked by how well they match the question's meaning (not just keywords).

**How:** The `search()` function converts the question to a vector using `embed_question()`, queries the ChromaDB collection (opened via `open_collection()`), and returns the top 5 results. The similarity score is calculated as `1 - cosine_distance`, clamped to the range [0, 1] to handle any floating-point edge cases.

**Output:** A list of up to 5 dicts (fewer if the index has fewer rules), sorted best-match first, each containing:
- All metadata fields: `rule_id`, `title`, `text`, `source`
- `score`: A float from 0 (unrelated) to 1 (perfect match)

**Test:** `test_the_closest_rule_comes_first()` verifies the fake embedder points at FIN-003 and it ranks first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms descending score order and presence of all required fields.

---

### FR3: Filter citations to only real rule IDs
**What:** Extract rule IDs mentioned in Gemini's reply, but return only those IDs that the search actually found—preventing hallucinated sources.

**How:** The `found_rule_ids()` function uses the `RULE_ID` regex pattern (`[A-Z]+-\d{3}`) to find all rule ID mentions in the reply, then filters to keep only IDs present in the passages list. Each ID appears once in the output, in the order the reply first mentions it.

**Output:** A list of rule ID strings (e.g., `["FIN-001", "FIN-003"]`) in first-mention order, with duplicates removed.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies that FIN-099 (made-up) is filtered out while FIN-001 (found) is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms handler.py only cites FIN-001 when the reply mentions both FIN-001 and FIN-099.

---

## Guardrails

### G1: No hallucinated sources
**Risk:** Gemini may invent plausible-sounding rule IDs (e.g., FIN-099) that don't exist in the handbook.

**Prevention:** The `found_rule_ids()` function acts as a filter: it only returns IDs that appear in both the reply AND the passages the search found. Handler.py uses this filtered list to build citations.

**Enforcement:** The test `test_a_made_up_rule_is_never_shown_as_a_source()` explicitly checks that FIN-099 (mentioned in reply but not in passages) never appears in the citations list.

---

### G2: Preserve given infrastructure
**Risk:** Modifying provided functions could break Module 1 functionality or introduce API key exposure.

**Prevention:** Only three functions are modified: `split_into_rules()`, `search()`, and `found_rule_ids()`. All other functions in `build_index.py`, `handbook_search.py`, `handler.py`, and `main.py` remain unchanged. No `.env` file is read or printed.

**Enforcement:** The execution plan checklist explicitly lists which files change and which don't. Manual code review confirms no changes to given functions.

---

### G3: Consistent parsing prevents missing or duplicate rules
**Risk:** Incorrect parsing could cause a rule to swallow the next rule's text, or split one rule into multiple passages.

**Prevention:** The regex `RULE_ID_PATTERN` precisely identifies rule boundaries at `###` headings. The parsing logic captures text until the next `###` (not `##`), ensuring section headers don't create false boundaries.

**Enforcement:** Test expects exactly 12 rules (the known count). Test also verifies FIN-001's text contains "2,500" (its own content) but not "FIN-003" (the next rule's ID), proving correct boundaries.

---

## Testing Strategy

**Unit tests (no API key needed):** 
- `tests/test_module2.py` uses the saved handbook, a fake embedder returning fixed vectors, and an in-memory ChromaDB collection. Tests verify parsing (12 rules with correct boundaries), searching (best match first, correct score calculation), and filtering (only real IDs kept).

**Integration tests (API key required):**
- `uv run build_index.py` builds the real index and must report "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001 (and only rules actually mentioned)
- `uv run ask.py "What does rule FIN-099 say?" --as E012` must show NO citation for FIN-099 (the made-up ID)

**Code quality:**
- `uv run check.py` runs linting/formatting checks and must pass all lines

---

## Success Criteria

1. All tests in `tests/test_module2.py` pass (live test skipped without RUN_LIVE=1)
2. `uv run build_index.py` ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 in its citations
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no FIN-099 citation
5. `uv run check.py` passes every line
