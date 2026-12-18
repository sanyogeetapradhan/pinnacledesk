# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When parsing the handbook, should a rule's text include everything up to the next `###` heading (including any `##` section headings that might appear), or should we stop at any heading marker?

**Options:**
A. Include everything until the next `###` heading (rule heading) - ignore `##` headings in between
B. Stop at any heading marker (`##` or `###`)
C. Only capture text in the first paragraph after the rule heading
D. Other (please describe)

**Recommended:** A
**Why:** The handbook structure shows `##` headings like "Who approves a claim" that are section headers, not rule boundaries. Rules are marked with `###` and the RULE_ID_PATTERN.

[Answer]:A

---

## Question 2: Score calculation safety
When calculating score = 1 - distance, should we clamp negative values to 0 if Chroma returns a distance > 1?

**Options:**
A. Yes, clamp to [0, 1] range using max(0, min(1, 1 - distance))
B. No, trust that Chroma cosine distance is always in [0, 1]
C. Raise an error if distance is outside [0, 1]
D. Other (please describe)

**Recommended:** A
**Why:** Defensive coding - handles any edge cases or floating-point errors gracefully.

[Answer]:A

---

## Question 3: Rule ID extraction order
When finding rule IDs in the reply, should we preserve the first occurrence of each ID or all occurrences?

**Options:**
A. First occurrence only - each ID appears once in the returned list
B. All occurrences - if the reply mentions FIN-001 three times, include it three times
C. First occurrence, but skip duplicates entirely
D. Other (please describe)

**Recommended:** A
**Why:** The requirement says "in the order the reply first names them", implying one entry per ID in first-mention order.

[Answer]:A

---

## Question 4: Empty search results
If the handbook index is empty or the search returns no passages, should `search()` return an empty list or raise an error?

**Options:**
A. Return an empty list []
B. Raise a descriptive exception
C. Return None
D. Other (please describe)

**Recommended:** A
**Why:** handler.py already checks `if passages:` and handles empty lists gracefully. Raising an error would require changing handler.py, which is given.

[Answer]:A

---

## Question 5: Rule ID case sensitivity
Should `found_rule_ids()` match rule IDs case-sensitively (FIN-001 ≠ fin-001) or case-insensitively?

**Options:**
A. Case-sensitive - only exact matches like "FIN-001"
B. Case-insensitive - match "fin-001", "FIN-001", "Fin-001" all as FIN-001
C. Normalize both the reply and passage IDs to uppercase before matching
D. Other (please describe)

**Recommended:** A
**Why:** The RULE_ID pattern requires capital letters `[A-Z]+-\d{3}`, and the handbook only uses uppercase IDs. Simpler and more explicit.

[Answer]:A

---

## Assumptions

1. **Handbook structure is consistent**: All rules follow the pattern `### **RULE-ID Title**` as shown in the saved handbook.

2. **Chroma distance metric**: The collection uses cosine distance (as set in build_index.py with `"hnsw:space": "cosine"`), which returns values in [0, 2] range, but typically [0, 1] for normalized vectors.

3. **Embedding consistency**: The same embedding model (gemini-embedding-2) is used for both indexing (RETRIEVAL_DOCUMENT) and querying (RETRIEVAL_QUERY), ensuring comparable vectors.

4. **TOP_K constant**: The value of TOP_K (5) in handbook_search.py is sufficient and doesn't need to change. If fewer than 5 passages exist, return all available.

5. **No multiline rule IDs**: Rule IDs in the reply appear on a single line, not split across lines (e.g., "FIN-\n001" won't occur).

6. **Given functions work correctly**: The provided `open_collection()`, `embed_question()`, download, cleaning, and embedding functions work as documented and need no changes.

7. **Test validity**: The locked test file (`tests/test_module2.py`) correctly represents the requirements and doesn't contain errors.
