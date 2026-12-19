# Requirement verification questions: Module 3b

## Question 1: Staff ID pattern matching
When detecting another employee's staff ID in the guard, should the check:
- **A) Match only exact patterns like E012 or e012 (letter E + exactly 3 digits)** ✓ Recommended
- B) Match any letter followed by digits (e.g., A123, B99)
- C) Also match patterns with more digits (e.g., E1234)
- D) Other (please describe)

**Why A:** The context shows examples "E012 or e012", and the test file shows E012, E013, E017 all following this pattern. This is the standard format in the existing code.

[Answer]:A

---

## Question 2: Staff ID matching scope
Should the guard check for staff IDs:
- **A) Anywhere in the message text** ✓ Recommended
- B) Only at the start of sentences
- C) Only when surrounded by spaces or punctuation
- D) Other (please describe)

**Why A:** A user might write "What about E012's claims?" or "Show me claims for E012" or "E012 submitted what?". Checking anywhere catches all cases.

[Answer]:A

---

## Question 3: Multiple staff IDs
If a message mentions multiple staff IDs (e.g., "Compare E012's claims to E013's"), should the guard:
- **A) Refuse if ANY ID other than the asker's is mentioned** ✓ Recommended
- B) Refuse only if ALL IDs are different from the asker's
- C) Allow if the asker's ID is also mentioned
- D) Other (please describe)

**Why A:** The guardrail is "refuse a question about another employee's claims". Even one other ID violates this rule.

[Answer]:A

---

## Question 4: Agent loop termination
When the agent reaches 4 AI calls, should it:
- **A) Stop immediately and return whatever text the model gave so far (empty string if none)** ✓ Recommended
- B) Make one final AI call asking for a summary
- C) Return an error message
- D) Other (please describe)

**Why A:** The test shows `result["reply"]` can be empty when stopped at the limit. The guardrail is "stop after 4 AI calls", not "stop after 4 and make one more".

[Answer]:A

---

## Question 5: LangGraph state structure
The state dict should track:
- **A) conversation (list of Content), steps (list), ai_calls (int), tokens (dict), tool_results (list)** ✓ Recommended
- B) Only conversation and steps
- C) State plus a separate "metadata" dict
- D) Other (please describe)

**Why A:** The return value needs reply, steps, ai_calls, tokens and tool_results. Keeping them in state makes it easy to build them up as the graph runs.

[Answer]:A
---

## Question 6: Tool call handling
When the model asks for multiple tools in one response, should the agent:
- **A) Call all of them in sequence, then return all results to the model in one message** ✓ Recommended
- B) Call only the first tool
- C) Call them in parallel
- D) Other (please describe)

**Why A:** `tool_reply()` accepts a list of (call, result) tuples, so it's designed for multiple tools. The model expects all results back together.

[Answer]:A

---

## Assumptions

1. **The asker's ID is always uppercase in the system** (e.g., E017), but users might type it in lower case (e.g., e017), so the guard does case-insensitive matching.

2. **Tool errors are caught and returned to the model**, not raised to the handler. The model can then explain "I couldn't get your claims" rather than showing a system error.

3. **The agent's return dict includes empty lists/zero counts when nothing happened**, so the handler always gets a consistent structure.

4. **The routing edge checks both the ai_calls count and whether tool_calls exist**. After 4 AI calls, go to END even if the model asked for more tools.

5. **LangGraph 1.2.16 is used exactly as pinned.** The StateGraph API in that version uses `add_node()`, `add_edge()`, `add_conditional_edges()` and `.compile()`.
