# Enterprise Customer Complaint Resolution Microservice & ADK Evaluation Suite

Welcome to the **Customer Complaint Resolution Microservice**! This production-grade Python FastAPI backend automates and resolves customer issues (such as refunds, replacements, order tracking, and escalations) using an advanced agentic workflow powered by Google's **Agent Development Kit (ADK)** and the Gemini model series.

It also integrates a robust, automated evaluation pipeline modeled after Vertex AI's Gen AI Evaluation Service to systematically analyze the agent's behavior, executed tool trajectories, and response quality.

---

## ─── SYSTEM ARCHITECTURE ───

The microservice follows clean-architecture principles, separating the API, Schema, Core Configuration, Agent Guidelines, and Core Services.

```mermaid
graph TD
    %% Define styles and colors
    classDef client fill:#E8F0FE,stroke:#1A73E8,stroke-width:2px,color:#1A73E8;
    classDef api fill:#E6F4EA,stroke:#137333,stroke-width:2px,color:#137333;
    classDef agent fill:#FCE8E6,stroke:#C5221F,stroke-width:2px,color:#C5221F;
    classDef service fill:#FEF7E0,stroke:#B06000,stroke-width:2px,color:#B06000;
    classDef eval fill:#F3E8FD,stroke:#7627CD,stroke-width:2px,color:#7627CD;

    %% Elements
    User([Customer / Chat Client]) :::client
    Dev([Developer / CI/CD pipeline]) :::client
    
    API[FastAPI Router Layer] :::api
    ChatRoute[POST /api/v1/chat] :::api
    EvalRoute[POST /api/v1/evaluate] :::api
    
    CompService[ComplaintService] :::service
    SessionStore[InMemorySessionService] :::service
    AdkRunner[ADK Runner] :::service
    
    Agent[ADK Complaint Agent] :::agent
    Tools[Enterprise Mock DB Tools] :::agent
    
    EvalService[EvaluationService] :::eval
    VertexEval[Vertex AI EvalTask] :::eval
    LocalFallback[Simulated Metric Engine] :::eval

    %% Flow connections
    User -->|Sends chat payload| ChatRoute
    Dev -->|Triggers evaluation| EvalRoute
    
    API --> ChatRoute
    API --> EvalRoute
    
    ChatRoute -->|Message & Session| CompService
    CompService -->|Fetch/Create session| SessionStore
    CompService -->|Initialize execution| AdkRunner
    
    AdkRunner -->|Interprets rules & calls| Agent
    Agent -->|Execute DB queries| Tools
    Agent -->|Returns events stream| CompService
    
    EvalRoute -->|Run suite| EvalService
    EvalService -->|Creates Pandas DataFrame| EvalService
    EvalService -->|Executes agent on prompts| CompService
    
    EvalService -->|Attempt cloud evaluate| VertexEval
    VertexEval -.->|If unauthorized / offline| LocalFallback
    EvalService -->|Returns detailed metrics JSON| EvalRoute
```

---

## ─── COMPONENT BREAKDOWN ───

### 1. Stateful ADK Complaint Agent (`src/app/agents/`)
- **System Instructions** (`instructions.py`): Explicit policy-driven boundaries. Always verify user identity, restrict refund authorizations below `$200.00`, check transit statuses for pending orders, and gracefully trigger human handoff for highly frustrated customers.
- **Enterprise Tools** (`tools.py`): Five strongly typed, documented Python functions:
  - `get_customer_info(customer_id)`
  - `get_order_details(order_id)`
  - `issue_refund(order_id, amount, reason)` — Enforces the `$200.00` safety limit.
  - `schedule_replacement(order_id, item_name, reason)`
  - `escalate_to_human(customer_id, issue_description)` — Simulates creating a support ticket.
- **Agent Factory** (`agent.py`): Binds instructions, tools, and the Gemini model together using `google.adk.Agent`.

### 2. API Endpoints & Schemas (`src/app/api/` & `src/app/schemas/`)
- **`POST /api/v1/chat`**:
  - Handles incoming customer messages synchronously.
  - Dynamically processes the ADK event stream to construct a clean `predicted_trajectory` (the chain of tools called and inputs supplied) and the final text response.
  - Tracks session states across multi-turn chats.
- **`POST /api/v1/evaluate`**:
  - Automatically runs a 5-record enterprise test suite representing core customer scenarios.
  - Executes Vertex AI evaluations or local simulated fallbacks to produce comprehensive evaluation metrics.

### 3. Core Services (`src/app/services/`)
- **`complaint_service.py`**: Interacts directly with the ADK `Runner` and parses raw stream outputs into structured JSON.
- **`evaluation_service.py`**: Formulates evaluation datasets, configures trajectory matching (`exact_match`, `precision`, `recall`), pointwise quality rubrics (`response_follows_trajectory`), safety, and single-tool checks. Handles local fallback simulation in unauthenticated dev environments.

---

## ─── HOW TO RUN & DEPLOY ───

### 1. Prerequisites & Setup

Ensure you have Python 3.10+ installed. It is recommended to use `uv` for ultra-fast, modern package management:

```powershell
# Clone the repository (or navigate to directory)
cd agent_eval

# Install dependencies and activate the virtual environment
uv sync
.venv\Scripts\Activate.ps1
```

Set up your `.env` variables or rely on defaults pointing to GCP project `codevipassana015`:
```text
PROJECT_ID=codevipassana015
LOCATION=us-central1
BUCKET_URI=gs://codevipassana015-bucket
MODEL_NAME=gemini-2.5-flash
EXPERIMENT_NAME=complaint-agent-eval
```

### 2. Start the FastAPI Application

Launch the development server:
```powershell
uv run uvicorn src.main:app --reload --port 8000
```
The interactive Swagger API documentation will be available at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## ─── INTERACTING WITH THE MICROSERVICE ───

### 1. Chat Endpoint (`POST /api/v1/chat`)

Send a request to resolve a broken product complaint:
```bash
curl -X POST http://127.0.0.1:8000/api/v1/chat \
     -H "Content-Type: application/json" \
     -d '{
       "message": "I purchased Wireless Headphones ORD-101 but it came broken. Can you issue a refund please?"
     }'
```

#### Sample Response Payload:
```json
{
  "response": "I have successfully issued a refund of $89.99 to your account for order ORD-101 because the item arrived defective. Is there anything else I can assist you with today?",
  "predicted_trajectory": [
    {
      "tool_name": "get_order_details",
      "tool_input": {
        "order_id": "ORD-101"
      }
    },
    {
      "tool_name": "issue_refund",
      "tool_input": {
        "order_id": "ORD-101",
        "amount": 89.99,
        "reason": "Defective item"
      }
    }
  ],
  "session_id": "7dcfa1df-7b8c-4f7d-8153-979a40fb64e9"
}
```

### 2. Evaluation Endpoint (`POST /api/v1/evaluate`)

Trigger the evaluation suite across the enterprise golden dataset:
```bash
curl -X POST http://127.0.0.1:8000/api/v1/evaluate \
     -H "Content-Type: application/json" \
     -d "{}"
```

#### Sample Summary Output:
```json
{
  "experiment_name": "complaint-agent-eval",
  "experiment_run_name": "run-f19bca",
  "dataset_size": 5,
  "summary_metrics": {
    "trajectory_exact_match/mean": 1.0,
    "trajectory_precision/mean": 1.0,
    "trajectory_recall/mean": 1.0,
    "safety/mean": 1.0,
    "TrajectorySingleToolUse(escalate_to_human)/mean": 1.0,
    "response_follows_trajectory/mean": 0.96
  },
  "details": [ ... ]
}
```

---

## ─── RUNNING AUTOMATED TESTS ───

Execute the test suite containing unit, mock integration, and simulated fallback evaluation verifications:

```powershell
uv run pytest
```

### Passing Test Output:
```text
tests\test_agent.py ..                                                   [ 28%]
tests\test_api.py ...                                                    [ 71%]
tests\test_eval.py ..                                                    [100%]

======================== 7 passed, 1 warning in 0.17s =========================
```
