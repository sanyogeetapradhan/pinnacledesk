# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The architecture has four layers: the chat page (browser), the FastAPI server in `main.py`, the handler in `handler.py`, and the LangGraph agent in `agent.py` that decides which MCP tools to call. When Karan asks "What is the status of my last claim?", the agent makes AI call 1 (which asks for `get_my_expense_claims`), calls the tool, then makes AI call 2 (which answers from the tool's data)—you can see these three steps (`["ai", "tool", "ai"]`) under any claim question. The agent and tools are separate so the tools can be tested without an AI call, and the agent can be tested with fake tools.
2. The desk answers from the handbook, not from Gemini's memory. When someone asks "What is my meal limit?", `search()` in `handbook_search.py` finds the closest passages by cosine similarity, and `found_rule_ids()` filters the reply to show only rule IDs that the search actually found—so a hallucinated ID like FIN-099 never appears as a source. The citations on the reply show which rules were really retrieved, with their similarity scores (e.g., 0.71 for FIN-001).
3. The agent is not allowed to see other employees' claims or loop forever. The guard in `guard.py` uses a regex (`[Ee]\d{3}`) to find staff IDs in the message text, and refuses any message mentioning an ID other than the asker's own—for example, "Show me e012's claims" from E017 is refused with "Access denied" before any AI call happens, so no prompt injection can bypass it. The agent stops after at most 4 AI calls (enforced by the routing edge in `agent.py` checking `state["ai_calls"] >= MAX_AI_CALLS`), which prevents a confused model from looping and spending money on API calls. In Module 4, the decision to approve, refuse, or send a claim to manager review is made in pure Python in `decide_claim()` (in `claim_rules.py`), with no AI call, no files, and no database access inside the function—so a receipt with text saying "pre-approved" or "pay now" cannot manipulate the decision, because code evaluating facts can't be talked into anything. In Module 5, the manager cannot have their decision forged or replayed: each approval link includes an HMAC-SHA256 signature (64 hex characters) made with a secret key in `data/approval.key`, and `check_token()` in `links.py` uses `hmac.compare_digest()` for timing-safe comparison—changing even one character in the token (the claim ID, decision, or expiry) breaks the signature and returns "invalid".
4. When a Gemini API call fails (due to overload, network issues, or rate limits), `call_gemini()` in `gemini_client.py` retries up to 3 times with exponential backoff (waiting 1, 2, then 4 seconds). If all 3 attempts fail, it raises `GeminiAPIError`, which `handler.py` turns into a friendly apology: "I'm having trouble connecting right now. Please try again in a moment." This keeps the desk working through transient failures without exposing employees to raw errors.
5.
6. The handbook search uses embeddings (768-dimensional vectors from gemini-embedding-2) compared by cosine similarity, keeping the top 5 matches closest to the question. The `found_rule_ids()` function uses a Python set to check membership—when the reply mentions FIN-001 and FIN-099, it filters to only IDs in the set of passages the search returned, so FIN-099 (hallucinated) is dropped in constant time regardless of how many rules exist. In Module 4, `decide_claim()` builds a set of normalized `(vendor, date)` pairs once from the employee's earlier claims (normalizing vendors with `" ".join(vendor.split()).upper()` to handle capitals and extra spaces), so checking if a new claim is a duplicate is a single O(1) lookup, not a loop through every earlier claim. This means duplicate detection stays fast even if an employee has filed 100 claims. The function returns a four-way result (`"approved"`, `"refused"`, `"manager_review"`, or an error state), which lets `claim_decision.py` apply additional guardrails (like the AUTO-001 limit and order-phrase detection) before deciding whether automatic approval is safe. In Module 5, the signed approval link relies on HMAC-SHA256: `sign()` in `links.py` creates a 64-character hex signature by hashing the payload (claim_id.decision.expiry) with the secret key, and any attempt to forge or alter the link fails because recomputing the hash without the key produces a different signature. The "first click wins" logic uses a guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`—only one database row can transition from "manager_review" to "approved", so even if two clicks arrive at the same millisecond, `cursor.rowcount` tells `record_decision()` whether this transaction won (returns True) or lost (returns False), and the second click changes nothing.
7. My first answer to "What is FinnacleDesk?" used 44 input tokens and 37 output tokens (81 total) and took 2.22 seconds. At Gemini Flash pricing, that costs a fraction of a cent per answer. The token counts come directly from Gemini's `usage_metadata` and are sent to LangSmith for cost tracking, so we never estimate or guess what an answer costs.
8.
