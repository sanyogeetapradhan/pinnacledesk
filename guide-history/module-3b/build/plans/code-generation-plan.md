# Code generation plan: Module 3b

## guard.py

- [x] Import `re` for regex pattern matching
- [x] In `refusal_for()`, define the staff ID regex pattern `[Ee]\d{3}` to match E012, e012, etc.
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Convert the asker_id to uppercase for comparison
- [x] Loop through found IDs: if any ID (uppercased) differs from the asker's ID, return a refusal dict
- [x] The refusal dict has `title` (e.g., "Access denied") and `reason` (plain explanation for the employee)
- [x] If no other employee's ID is found, return None

## agent.py

- [x] Import `TypedDict` from `typing` for the state structure
- [x] Import `StateGraph` and `END` from `langgraph.graph`
- [x] Import functions from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `Content` and `Part` from `google.genai.types`
- [x] Define `AgentState` as a TypedDict with fields: conversation (list), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list), reply (str), tool_calls (list)
- [x] Define `model_step(state)`: get tools from session, call the model with conversation and tools, append model's Content to conversation, increment ai_calls, add tokens, add ai_step to steps, store tool_calls, extract reply text, return updated state dict
- [x] Define `tool_step(state)`: for each tool call, call it via call_tool with asker_id, catch exceptions and store them, append tool_reply to conversation, add tool_step entries to steps, add tool results to tool_results, return updated state dict
- [x] Define `should_continue(state)`: if ai_calls >= MAX_AI_CALLS or no tool_calls, return "END", else return "tool_step"
- [x] In `answer()`, get the list of tools from the session via `await list_tools(session)`
- [x] Create initial state dict with user's message in conversation, empty lists for steps/tool_results, zeros for counts
- [x] Build StateGraph with AgentState
- [x] Add nodes: "model_step" and "tool_step"
- [x] Set entry point to "model_step"
- [x] Add conditional edge from "model_step" using should_continue
- [x] Add edge from "tool_step" back to "model_step"
- [x] Compile the graph
- [x] Run the graph with initial state (need to pass session and asker_id via closures in the step functions)
- [x] Extract final state and return dict with reply, steps, ai_calls, tokens, tool_results

## Implementation note
The step functions need access to `session` and `asker_id`. I'll define them as nested functions inside `answer()` so they can access these values from the outer scope. This is cleaner than passing them through state.
