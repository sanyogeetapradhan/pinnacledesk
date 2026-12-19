# Execution plan: Module 3b

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`. Use a regex to find all staff IDs in the text (pattern `[Ee]\d{3}`), then check if any ID other than the asker's is present. Return `{"title": "...", "reason": "..."}` if found, otherwise None.

**Why first:** The guard is simpler than the agent, and it must work before the agent runs. Testing it separately confirms the guardrail works.

### 2. `agent.py`
Fill in `answer(session, text, asker_id)` as a LangGraph StateGraph:
- State: TypedDict with conversation (list), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list), reply (str), and tool_calls (list from last AI response)
- Nodes: `model_step` (calls the AI model, appends its Content to conversation, updates tokens, adds ai_step to steps) and `tool_step` (calls each requested tool, appends tool_reply to conversation, adds tool_step entries to steps)
- Routing edge: after model_step, go to END if ai_calls >= 4 or no tool_calls, otherwise go to tool_step; after tool_step, always go back to model_step
- Initialize conversation with the user's message, compile the graph, run it, and return the final state as the required dict

**Why second:** The agent depends on the guard having run first (via handler.py). Building it after the guard lets us test the full flow.

## Tests to write

No new test files. The locked test file `tests/test_module3b.py` already has:
- Guard tests: refuse other IDs, allow own ID or no ID
- Agent tests: tool call then answer, steps in order, token sum, 4-call limit
- Integration test: two messages through the chat route

I will run these tests to verify the implementation.

## What will not be done

- **Conversation memory:** The agent starts each message with a fresh conversation. Multi-turn memory is in the full build.
- **Questions back to the user:** If the agent can't answer, it says "contact Finance team". It doesn't ask the user for more details.
- **YAML allow-list:** Any employee can use any tool. Role-based tool access is in the full build.
- **Custom test files:** The locked tests cover all requirements. Extra tests are not needed for this module.
- **Changes to given files:** `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` stay exactly as given.

## Order of work

1. Implement `guard.refusal_for()` with regex pattern matching and case-insensitive comparison
2. Implement `agent.answer()` with LangGraph StateGraph, two nodes, and routing edge
3. Run `uv run pytest tests/test_module3b.py` to verify all tests pass
4. Run the four success criteria commands from the module prompt
5. Run `uv run check.py` to verify code quality
