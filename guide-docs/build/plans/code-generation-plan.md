# Code Generation Plan - Module 2

## Implementation Steps

### Phase 1: Parse handbook into rules

- [x] **Step 1.1:** Implement `split_into_rules()` in `build_index.py`
  - Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
  - Extract rule_id (group 1) and title (group 2) from each match
  - Calculate text boundaries: from end of current heading to start of next heading
  - For the last rule, capture to end of text
  - Strip whitespace from extracted text
  - Build full_content as `f"{rule_id} {title}\n\n{text}"`
  - Return list of dicts with keys: rule_id, title, text, full_content

- [x] **Step 1.2:** Run parsing tests
  - Execute `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
  - Execute `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`
  - Verify both tests pass

### Phase 2: Search handbook by semantic similarity

- [x] **Step 2.1:** Implement `search()` in `handbook_search.py`
  - Call `embed_question(question)` to get query vector
  - Call `open_collection()` to get ChromaDB collection
  - Query collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
  - Extract ids, distances, and metadatas from query results
  - Build passage list by iterating through results
  - For each passage, calculate score as `max(0.0, min(1.0, 1 - distance))`
  - Include all metadata fields (rule_id, title, text, source) plus score
  - Return list of passages (already sorted by Chroma, best first)

- [x] **Step 2.2:** Run search tests
  - Execute `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
  - Execute `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`
  - Verify both tests pass

### Phase 3: Filter citations to real rule IDs

- [x] **Step 3.1:** Implement `found_rule_ids()` in `handbook_search.py`
  - Use `RULE_ID.findall(reply)` to extract all rule ID mentions
  - Build set of valid IDs from passages: `{p["rule_id"] for p in passages}`
  - Filter found IDs to keep only those in valid set
  - Preserve first-mention order and remove duplicates using dict.fromkeys()
  - Return filtered list as `list(dict.fromkeys([id for id in found if id in valid]))`

- [x] **Step 3.2:** Run filtering tests
  - Execute `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
  - Execute `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`
  - Verify both tests pass

### Phase 4: Integration verification

- [x] **Step 4.1:** Run all unit tests together
  - Execute `uv run pytest tests/test_module2.py -v`
  - Verify all 6 non-live tests pass (live test skipped)

- [x] **Step 4.2:** Build the real index
  - Execute `uv run build_index.py`
  - Verify output ends with "Rules indexed: 12"

- [x] **Step 4.3:** Test meal limit query
  - Execute `uv run ask.py "What is my meal limit?" --as E012`
  - Verify response cites FIN-001
  - Verify citations list contains only rules mentioned in reply

- [x] **Step 4.4:** Test hallucination prevention
  - Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
  - Verify no citation appears for FIN-099 (made-up rule)

- [x] **Step 4.5:** Run code quality checks
  - Execute `uv run check.py`
  - Verify all checks pass

### Phase 5: Documentation and cleanup

- [x] **Step 5.1:** Verify no code changes needed
  - Confirm only split_into_rules(), search(), and found_rule_ids() were modified
  - Confirm no changes to handler.py, main.py, ui/, tests/test_module2.py

- [x] **Step 5.2:** Update guide-state.md
  - Mark current stage as "Finish (Deploy)"

## Notes

- **ChromaDB query API:** The `collection.query()` returns a dict with keys: `ids`, `distances`, `metadatas`, `documents`. We need the first three.
- **Score calculation:** Cosine distance is in [0, 1] for normalized vectors. Score = 1 means identical direction (perfect match), score = 0 means orthogonal (no similarity).
- **Order preservation:** `dict.fromkeys()` preserves insertion order in Python 3.7+, making it perfect for deduplication while maintaining first-mention order.
- **Error handling:** Let exceptions propagate naturally - the given code (handler.py) already wraps search calls in try/except.
