# Execution Plan - Module 2: RAG over the Handbook

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**What:** Fill the `split_into_rules()` function that parses the cleaned handbook text into 12 rule passages.

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all matches of `### **[A-Z]+-\d{3} Title**`
- For each match, extract `rule_id` (group 1) and `title` (group 2)
- Capture text from end of current heading to start of next heading (or EOF)
- Strip whitespace from text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why this order:** Must be done first because the tests need to parse rules, and `build_index.py` must run successfully to create the real index.

---

### 2. `handbook_search.py` - Implement `search()`
**What:** Fill the `search()` function that queries the ChromaDB index and returns scored passages.

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract results: ids, distances, metadatas from the query response
- Build list of passage dicts combining metadata fields with calculated score
- Calculate score as `max(0, min(1, 1 - distance))` for each passage
- Return passages sorted by score descending (Chroma already returns them sorted)

**Why this order:** Second because it depends on the collection structure created by `build_index.py`, and tests need search working before testing citation filtering.

---

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What:** Fill the `found_rule_ids()` function that filters reply mentions to only real rule IDs.

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule ID mentions from the reply
- Build a set of valid rule IDs from `passages` (extract `passage["rule_id"]` for each)
- Filter the found IDs to keep only those in the valid set
- Preserve first-mention order and remove duplicates (use dict.fromkeys() or manual tracking)
- Return the filtered list

**Why this order:** Last because it's pure Python logic with no external dependencies, and logically depends on understanding what `search()` returns.

---

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module2.py` already contains comprehensive tests:
- `test_the_handbook_splits_into_its_12_rules()` - validates FR1 (parsing)
- `test_each_rule_has_its_id_title_and_text()` - validates FR1 (content correctness)
- `test_the_closest_rule_comes_first()` - validates FR2 (search ranking)
- `test_passages_are_best_first_with_all_their_fields()` - validates FR2 (score and fields)
- `test_only_rule_ids_the_search_found_are_kept()` - validates FR3 (filtering)
- `test_a_made_up_rule_is_never_shown_as_a_source()` - validates FR3 (guardrail G1)
- `test_live_the_meal_question_finds_fin_001()` - integration test (requires RUN_LIVE=1)

**Manual integration tests via CLI:**
1. `uv run build_index.py` - should report "Rules indexed: 12"
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no FIN-099 citation
4. `uv run check.py` - all checks must pass

---

## What We Will NOT Do

1. **No new test files:** The locked tests are comprehensive; additional tests are suggested but not built unless specifically requested.

2. **No changes to given functions:** Will not modify `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`, or any code in `handler.py`, `main.py`, or `ui/`.

3. **No library upgrades:** Will keep `chromadb==1.5.9` as pinned in requirements, even if newer versions exist.

4. **No optimization:** Will not add caching, batch processing, or performance improvements beyond what's required for the three functions.

5. **No error handling beyond requirements:** Will not add extensive validation or custom exceptions unless tests fail without them. The given code handles errors; we follow that pattern.

6. **No UI changes:** Will not modify the web interface or CLI beyond what's needed to test the three functions.

7. **No documentation beyond docstrings:** Will not add README updates, API docs, or user guides—the module prompt defines the scope as "three functions."

---

## Work Summary

**Units of work:** One unit - implement three functions that work together to enable RAG (parse → search → filter).

**Estimated changes:** ~60 lines of new code across two files.

**Risk areas:** 
- Regex parsing must handle edge cases (last rule, empty lines)
- ChromaDB query API must match version 1.5.9 schema
- Score calculation must handle numerical edge cases

**Dependencies:** None external to the project. All infrastructure is already in place.
