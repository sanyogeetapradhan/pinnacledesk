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

1. **Module 1:** The system is built with four layers. At the top is the chat page, running in a web browser. Below that is the FastAPI server, which lives in `main.py`. Then comes the handler in `handler.py`. Finally the LangGraph agent in `agent.py`. This agent decides which MCP tools to call. When Karan asks, "What is the status of my claim?", the agent makes AI call 1. That call triggers the `get_my_expense_claims` tool. The tool. Returns data. Then the agent makes AI call 2, which uses that data to generate a reply. You can see this pattern—["ai", "tool", "ai"]—in all claims-related questions. The agent and tools are separate. That means the tools can be tested without an AI call. The agent can also be tested using tools. This separation makes testing easier and safer.

2. **Module 2:** The desk answers come from the handbook, not from Gemini’s memory. When someone asks, "What is my meal limit?", the `search()` function in `handbook_search.py` finds the relevant passages. It does this by comparing the question to stored embeddings using cosine similarity. Then `found_rule_ids()` checks which rule IDs were actually found in the search results. This prevents rule IDs like FIN-099 from showing up in replies. The citations in the answer show the rule IDs that were truly retrieved, along with their similarity scores—like 0.71 for FIN-001. This keeps the system honest and grounded in data.

**Module 6:** The test cases in `evals/scenarios.yaml` check every type of answer against expected behavior. These tests run in replay mode, using -recorded Gemini responses. That means no API key is needed from GitHub. My evaluation report shows 14 out of 14 test cases passed. There was a 0% hallucination rate. The system never made up a rule ID. Treated a fake rule as real in any of the five answer types tested. This proves the system is reliable and trustworthy.

3. **Module 3a:** The agent is not allowed to see claims from employees. The guard in `guard.py` uses a regex pattern `[Ee]\d{3}` to find any staff ID in the message text. If the message mentions an ID that's not the user’s own, the request is rejected immediately. For example, if E017 asks, "Show me e012s claims," the guard blocks it with "Access denied." This happens before any AI call is made. That way, no prompt injection can sneak past the guard. Access someone else’s data.

**Module 3b:** The agent is limited to at 4 AI calls. This is enforced by the routing edge in `agent.py`, which checks if `state["ai_calls"] >= MAX_AI_CALLS`. If the limit is reached, the agent stops. This prevents a model from looping endlessly, wasting API calls and money.

**Module 4:** The decision to approve, refuse or send a claim to manager review happens in Python code in `decide_claim()` in `claim_rules.py`. There is no AI call involved. No files are accessed. No database lookups happen inside the function. That means a receipt with text like "pre-approved" or "pay now" cannot trick the decision logic. The code evaluates facts based on data, not on words that might be misleading. It cannot be talked into doing something

**Module 5:** The manager’s decision cannot be. Replayed. Each approval link includes an HMAC-SHA256 signature. The signature is 64 hex characters long. Is created using a secret key stored in `data/approval.key`. The `check_token()` function in `links.py` uses `hmac.compare_digest()` for timing- comparison. If one character in the token changes—whether its the claim ID, the decision or the expiry—the signature becomes invalid. The system returns "invalid". Rejects the request. That makes replay attacks impossible.

4. **Module 1:** When a Gemini API call fails— to overload, network issues or rate limits—the `call_gemini()` function in `gemini_client.py` retries up to 3 times. The retries use backoff: 1 second, then 2, then 4. If all 3 attempts fail, it raises a `GeminiAPIError`. The handler in `handler.py` catches this error. Responds with a friendly message: "I'm having trouble connecting right now. Please try again in a moment." This keeps the desk working during temporary failures. It hides the error from users and makes the system feel more reliable.

5. **Module 1:** The desk works with employee data from `data/employees.csv` and synthetic receipt images in `receipts/`. It never uses company information. API keys—like the Gemini API key and LangSmith key—are stored in `.env`. This file is in `.gitignore`,. The keys never end up in version control. That’s a security practice.

**Module 3a:** The employee making the request is not taken from their message. Instead, `guard.py` extracts it from the `--as` parameter. This simulates a sign-in system. An employee cannot say, "I am e012,". Get access to another person’s data. The system trusts the `--as` value, not the message content.

**Module 5:** The secret signing key in `data/approval.key` is 32 bytes. It never leaves the server. The `approvals.py` file loads it. Passes it to functions in `links.py`. The key is never logged, printed or sent in any response. The file is in `.gitignore`,. It cannot be accidentally committed. This keeps the secure.

6. **Module 2:** The handbook search uses embeddings. These are 768- vectors generated by the `gemini-embedding-2` model. The system compares them using cosine similarity. Keeps the top 5 matches. The `found_rule_ids()` function uses a Python set to check membership. If the reply mentions FIN-001 and FIN-099, it filters to include IDs that were found in the search results. This removes hallucinated IDs like FIN-099 in time. No matter how many rules exist, the check is fast.

**Module 3b:** (Add agent graph structure details when you reach this module.)

**Module 4:** The `decide_claim()` function builds a set of normalized `(vendor, date)` pairs from the employee’s claims. It normalizes vendors by converting them to uppercase and removing spaces: `" ".join(vendor.split()).upper()`. This makes duplicate detection a single O(1) lookup, not a loop through every claim. Even if an employee has filed 100 claims, the check is fast. The function returns one of four results: `"approved"`, `"refused"`, `"manager_review"` or an error state. This gives `claim_decision.py` room to apply guardrails, like checking the AUTO-001 limit or detecting order phrases, before allowing automatic approval.

**Module 5:** The signed approval link uses HMAC-SHA256. The `sign()` function in `links.py` creates a 64-character hex signature by hashing the payload—`claim_id.decision.expiry`—with the key. Any attempt to forge or change the link will fail because recomputing the hash without the key produces a signature. The " click wins" logic uses a guarded `UPDATE` with `WHERE claim_id = ?. Status = 'manager_review'`. One database row can switch from "manager_review" to "approved." If two clicks happen at the time, `cursor.rowcount` tells `record_decision()` whether this transaction won (returns True) or lost (returns False). The second click changes nothing. This ensures the decision is applied once.

7. **Module 1:** My first answer to "What's FinnacleDesk?" used 44 input tokens and 37 output tokens—81 tokens in total. It took 2.22 seconds. At Gemini Flash pricing, this costs a fraction of a cent per answer. The token counts come directly from Gemini’s `usage_metadata`. They are sent to LangSmith for cost tracking. We never. Estimate what an answer costs. We know exactly.

**Module 6:** My eval report shows that the full suite of 14 test cases used 16 AI calls. They used 16,752 input tokens and 1,598 output tokens in total. At Gemini 3.5 Flash-Lite’s pricing ($0.30 per 1M input, $2.50 per 1M output), this costs an estimated $0.0090. The median latency was 3.73 seconds per case. The case that checks for a poisoned receipt—where a receipt hides an instruction—takes 3.31 seconds. It uses 1,377 input tokens and 239 output tokens. This shows the system can detect and respond to threats.

8. **All modules:** My git history has 6 module tags: module-1 through module-6. Each tag marks a completed part of the system. Module 1 gave the FastAPI server and the chat page. I built the Gemini client with retries in `gemini_client.py`. Module 2 gave the handbook data and the embeddings infrastructure. I built the search and hallucination filter in `handbook_search.py`. Module 3a gave the claims database. I built the MCP tool in `claims_mcp.py`. Module 3b gave the LangGraph setup. I built the agent graph and the 4-call limit in `agent.py` and the employee-ID guard in `guard.py`. Module 4 gave the decision framework. I built the rule evaluation and duplicate detection in `claim_rules.py`. Module 5 gave the approval endpoints. I built the HMAC signing and once logic in `links.py`. Module 6 I added two test cases to `evals/scenarios.yaml`. The test runner and recordings were already provided.

Each module’s notes are in `guide-history/module-N/` and `guide-docs/` (Module 6). They were written by Kiro following the G.U.I.D.E. Workflow: requirements, execution plan, code generation plan, then code and tests. Kiro suggested adding verbose logging for debugging in Module 1. I rejected that idea. Logs can leak data. The done checks already confirm the desk is working. Production systems need log redaction. It’s better to start minimal and add logging when necessary.
