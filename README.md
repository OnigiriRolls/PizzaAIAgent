# Agent Capabilities

- Pizza assistant (classifier agent (default model or Jev), menu agent, order agent, order_native agent, sum agent);
- IT asset assistant;
- Deterministic laptop conversation;
- Generic LLM classifier.

## Capabilities

### HTTP routes

| Capability | What it does | Inputs | Example request | Example response | Persists |
|---|---|---|---|---|---|
| `POST /pizza-agent/chat` | Classifies a pizza request and routes it to menu, order, sum, or fallback handling. Returns an order draft and, for drafts, a pending confirmation. | `x-api-key`, `thread_id`, `message`, optional `use_native_approval` (default `false`) | `{"thread_id":"pizza-1","message":"What pizzas do you have?","use_native_approval":false}` | `{"message":"OK","data":{"thread_id":"pizza-1","answer":"...","order":null,"pending_action":null}}` | Conversation history in SQLite; pending actions in process memory. |
| `POST /pizza-agent/confirm` | Approves or rejects a pending pizza order created by the non-native flow. | `x-api-key`, `pending_id`, `thread_id`, `decision` (`approve` or `reject`) | `{"pending_id":"<uuid>","thread_id":"pizza-1","decision":"approve"}` | `{"message":"OK","data":{"pending_id":"<uuid>","status":"approved","order":{...},"message":"Order confirmed successfully."}}` | Order confirmation state in process memory. |
| `POST /pizza-agent/native-confirm` | Resolves a deferred native tool approval for a pizza order. | `x-api-key`, `thread_id`, `tool_call_id`, `decision` (`approve` or `reject`) | `{"thread_id":"pizza-1","tool_call_id":"call-456","decision":"approve"}` | `{"message":"OK","data":{"thread_id":"pizza-1","answer":"...","decision":"approve"}}` | Conversation history in SQLite. |
| `GET /threads` | Lists pizza-agent threads owned by the authenticated user. | `x-api-key` | `GET /threads` | `{"message":"OK","data":{"threads":[{"thread_id":"pizza-1","user_id":"8","title":"...","created_at":"...","updated_at":"..."}]}}` | Thread metadata in SQLite. |
| `DELETE /threads/{thread_id}` | Deletes one pizza-agent thread and its checkpoints. Owner only. | `x-api-key`, path `thread_id` | `DELETE /threads/pizza-1` | `{"message":"OK","data":{"thread_id":"pizza-1","deleted":true}}` | Deletes thread metadata and conversation checkpoints from SQLite |
| `POST /text/stats` | Counts characters, words, and the longest word in a text. | `text` | `{"text":"Salut lume"}` | `{"message":"OK","data":{"chars":10,"words":2,"longest_word":"Salut"}}` | - |
| `POST /llm/chat` | Classifies a message as `BUG`, `FEATURE`, or `OTHER` with a summary and confidence. | `message` | `{"message":"The app crashes when I log in."}` | `{"message":"OK","data":{"answer":{"category":"BUG","summary":"Login crash","confidence":0.91}}}` | - |
| `POST /agent/chat` | IT asset assistant. Answers questions about the authenticated user's assets. | `x-api-key`, `message` | `{"message":"What assets are assigned to me?"}` | `{"message":"OK","data":{"answer":"You have a Copilot License and a JetBrains License."}}` | - |
| `POST /agent-graph/chat` | Same IT asset assistant, wrapped in a LangGraph thread with in-memory history. | `x-api-key`, `thread_id`, `message` | `{"thread_id":"asset-1","message":"Show me my assets."}` | `{"message":"OK","data":{"thread_id":"asset-1","answer":"..."}}` | Conversation history in process memory. |
| `POST /conversation/message` | Deterministic laptop conversation: lists laptops, finds the newest, and returns its asset ID. | `x-api-key`, `thread_id`, `message` | `{"thread_id":"laptop-1","message":"Show me the available laptops."}` | `{"message":"OK","data":{"thread_id":"laptop-1","answer":"Available laptops: ...","history":["Show me the available laptops."]}}` | Conversation history in process memory. |

### Model-callable tools

All tools are on MCP server, except for `list_user_assets` and `get_asset`.

| Capability | What it does | Inputs | Example request | Example response | Persists |
|---|---|---|---|---|---|
| `get_available_pizzas` | Lists pizzas with stock greater than zero. | none | "What pizzas do you have?" | `[{"id":1,"name":"Margherita","price":28.0,"quantity":15}]` | - |
| `get_pizza_details` | Returns one pizza by ID, including unavailable pizzas. | `pizza_id` (integer) | "Tell me about pizza 1." | `{"id":1,"name":"Margherita","ingredients":["tomato sauce","mozzarella","basil"],"price":28.0,"quantity":15}` | - |
| `check_availability` | Checks whether a requested quantity of a pizza is in stock. | `pizza_id` (integer), `requested_quantity` (integer, default `1`) | "Do you have 2 Margherita pizzas?" | `{"available":true,"pizza_name":"Margherita","requested_quantity":2,"stock_quantity":15,"message":"Sufficient stock available."}` | - |
| `calculate_total` | Calculates the order total from pizza IDs and quantities. | `items` (list of `{pizza_id, quantity}`) | "What is the total for 2 Margherita pizzas?" | `56.0` | - |
| `add_numbers` | Adds two integers. | `a` (integer), `b` (integer) | "Add 1 and 2." | `3` | - |
| `submit_order_for_confirmation` | Submits a pizza order for explicit approval (native flow with deferred action). | `items` (list of `{pizza_id, quantity}`) | "Submit my order for confirmation." | Deferred approval payload with `tool_call_id`, tool name, and arguments | Conversation history in SQLite. |
| `list_user_assets` | Lists all assets assigned to the authenticated user. | none; user identity comes from the API key | "What assets are assigned to me?" | `[{"id":1005,"name":"Copilot License","status":"Assigned","user_id":8}]` | - |
| `get_asset` | Returns one asset belonging to the authenticated user. | `asset_id` (integer) | "Give me the details of asset 1005." | `{"id":1005,"name":"Copilot License","status":"Assigned","user_id":8}` | - |

## What it cannot do

- **No cross-thread memory.** Conversations in different threads are independent. /agent/chat does not retain conversation history.
- **Some data is lost on restart.** Pending actions, pizza stock, and in-memory histories from /agent-graph/chat and /conversation/message are lost. SQLite conversation history and native approvals survive.
- **Orders only update in-memory stock.**
- **User confirmations** Ordering pizzas requires user approval.
- **Limited authentication.** API keys map to fixed user IDs. There is no user registration, role management, or rate limiting.
- **Read-only IT assets.** The IT asset assistant can retrieve asset information but cannot create, update, assign, or delete assets.
- **No streaming or request cancellation.** Requests are synchronous. Repeated requests may create duplicate actions or orders.
- **Some routes are unauthenticated.** `/text/stats`, and `/llm/chat` do not require an API key. 

## Memory

### SQLite

`data/pizza_agent.db` is created on startup.

- `threads` table: `thread_id`, `user_id`, `title`, `created_at`, `updated_at`.
- LangGraph checkpoint tables for the pizza agent: conversation history, current order, and native pending approval.

Only the pizza-agent flow uses SQLite for conversation state. `/agent-graph/chat` and `/conversation/message` use in-memory graph savers instead.

### Mem0 - not yet

### In-memory state - lost on restart

- Non-native pending pizza actions and their statuses.
- Pizza stock counters.
- Thread-owner maps for `/conversation/message` and `/agent-graph/chat`.
- In-memory graph histories for `/conversation/message` and `/agent-graph/chat`.

### How to delete memory

- `DELETE /threads/{thread_id}` deletes the SQLite checkpoints and the `threads` row for one pizza thread. The caller must own the thread.
- In-memory state clears on restart.

### What the model receives as context

- Pizza classifier & menu agent: all messages of the thread.
- Pizza order agent: all messages plus the current order as text.
- Native pizza order agent: the full native history stored in the SQLite checkpoint.
- Pizza calculator agent: only the current message.
- `/agent/chat`: no history; each request is independent.
- `/agent-graph/chat`: the history stored in its in-memory checkpointer.

## How to try

### Prerequisites

- Python 3.12
- `pip`
- Network access to the configured model provider

### Environment variables

Set these variable names locally.

| Variable | Purpose |
|---|---|
| `OPENROUTER_API_KEY` | API key for the model provider. |
| `DEFAULT_MODEL` | Model name used by the agents. |
| `JEV_API_URL` | JEV classifier URL. |
| `JEV_MODEL` | JEV model name. |

### Start the app

From the repository root:

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```
(Create the folder .metrics_dir if it doesn't exist)

Install and run:

```bash
pip install -r requirements.txt
pip install langgraph-checkpoint-sqlite aiosqlite
$env:PROMETHEUS_MULTIPROC_DIR = ".metrics_dir"
python -m flask --app src.app run
```

The API listens on `http://localhost:5000`.

### Three working curl commands

For the curl examples below, also set a shell variable named `API_KEY` to one of the local test keys defined in `src/config.py`.
```powershell
$env:API_KEY="test-key-user-8"
$API_KEY = "test-key-user-8"
```

1. Pizza agent menu question:

```powershell
$body = @{
    message = "What pizzas do you have? My favourite is Margherita."
    thread_id = "conversation-demo"
    use_native_approval = $false
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/pizza-agent/chat" -Method POST -Headers @{
    "x-api-key" = $API_KEY
} -ContentType "application/json" -Body $body
```

2. Pizza agent order (with native confirmation):

```powershell
$body = @{
    message = "I want to order 2 of my favourite pizza. Submit for confirmation"
    thread_id = "conversation-demo"
    use_native_approval = $true
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/pizza-agent/chat" -Method POST -Headers @{
    "x-api-key" = $API_KEY
} -ContentType "application/json" -Body $body
```

3. GET Threads per user:

```bash
curl.exe -X GET "http://localhost:5000/threads" -H "Content-Type: application/json" -H "x-api-key: $env:API_KEY"
```
## Swagger UI

Start Swagger UI using Docker:

```bash
docker run --rm -p 8080:8080 -e SWAGGER_JSON_URL=http://localhost:5000/swagger.json docker.swagger.io/swaggerapi/swagger-ui
```

Open Swagger UI at:

`http://localhost:8080`
