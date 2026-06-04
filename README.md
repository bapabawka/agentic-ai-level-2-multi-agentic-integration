# Project 2 – The Customer Resolution Squad (Retail Support AI) – README

## Introduction

The **Customer Resolution Squad** is an AI-driven customer support system built for a retail/e-commerce context. It uses a team of specialized AI agents, orchestrated with **Google's Agent Development Kit (ADK)**, to automatically handle customer inquiries in three main areas:

* **Order & Shipping Inquiries** – e.g., "Where's my order?", "When will my package arrive?"
* **Billing & Refund Requests** – e.g., "I was charged twice," "I want to return my item for a refund."
* **Technical Support** – e.g., "Your website crashes when I try to checkout," "The mobile app isn't working."

A central `SupportCoordinator` agent classifies each query and delegates it to the right specialist (Order, Billing, or Tech). When it is uncertain, it escalates to a human. Each specialist resolves the request by looking up structured data through an ADK `FunctionTool`.

### Key Highlights

* Multi-agent orchestration using Google ADK `LlmAgent` with `sub_agents` delegation.
* Each specialist is backed by a `FunctionTool` that queries local JSON data (orders, policies, knowledge base).
* Powered by the `gemini-2.5-flash` model.
* Responsible AI principles: accuracy, non-harm, politeness, and human escalation when uncertain.
* Domain-specific, but extensible design.

---

## System Architecture

### Components

* **SupportCoordinator** (`agent.py`, exported as `root_agent`): Classifies queries and delegates to specialists. Escalates to a human when uncertain.
* **OrderAgent** (`sub_agents/order/agent.py`): Fetches order status, shipping, and tracking info via `orders_tool`.
* **BillingAgent** (`sub_agents/billing/agent.py`): Explains return/refund/cancellation/warranty policies via `billing_tool`. May confirm refund eligibility up to $100; anything higher requires supervisor approval.
* **TechAgent** (`sub_agents/tech/agent.py`): Troubleshoots known issues and routes unresolved cases via `knowledge_base_tool`.

### Component Diagram

```mermaid
graph TD
    %% Nodes
    User([Customer])
    Coord[SupportCoordinator<br/>root_agent]

    subgraph "Specialist Squad (sub_agents)"
        OA[OrderAgent]
        BA[BillingAgent]
        TA[TechAgent]
    end

    subgraph "FunctionTools"
        OT[orders_tool]
        BT[billing_tool]
        KT[knowledge_base_tool]
    end

    subgraph "Data Sources (JSON)"
        ODB[(data/orders.json)]
        PDB[(data/policies.json)]
        KB[(data/knowledge_base.json)]
    end

    %% Flow
    User -->|Query| Coord

    Coord -->|Classify: Order| OA
    Coord -->|Classify: Billing| BA
    Coord -->|Classify: Tech| TA
    Coord -.->|Uncertain| Human([Human Escalation])

    %% Tool / Data Access
    OA --> OT --> ODB
    BA --> BT --> PDB
    TA --> KT --> KB

    %% Styling
    classDef source fill:#f9f,stroke:#333,stroke-width:2px;
    classDef agent fill:#bbf,stroke:#333,stroke-width:2px;
    classDef coord fill:#dfd,stroke:#333,stroke-width:2px;
    classDef tool fill:#ffd,stroke:#333,stroke-width:2px;

    class ODB,PDB,KB source;
    class OA,BA,TA agent;
    class Coord coord;
    class OT,BT,KT tool;
```

The coordinator and all specialists are real ADK `LlmAgent` instances. Delegation is handled natively by ADK through the coordinator's `sub_agents` list.

---

## Project Structure

```
.
├── agent.py                      # SupportCoordinator (root_agent) + delegation
├── __init__.py
├── sub_agents/
│   ├── order/agent.py            # OrderAgent + orders_tool
│   ├── billing/agent.py          # BillingAgent + billing_tool
│   └── tech/agent.py             # TechAgent + knowledge_base_tool
└── data/
    ├── orders.json               # Order records
    ├── policies.json             # Return / refund / shipping / warranty policies
    └── knowledge_base.json       # Troubleshooting articles + escalation paths
```

---

## Data Sources and Configuration

Each specialist agent reads from a JSON file under `data/` via its `FunctionTool`. No API keys are required for this offline prototype.

* **Order Database** (`data/orders.json`) — keyed by order ID under an `"orders"` object:
```json
{
  "orders": {
    "1001": {
      "customer_id": "C-4891",
      "status": "In Transit",
      "ETA": "2026-02-15",
      "carrier": "UPS",
      "tracking": "UPS12345",
      "items": [
        { "sku": "SKU-9921", "name": "Wireless Headphones", "qty": 1, "price": 89.99 }
      ],
      "order_date": "2026-02-10",
      "total": 89.99,
      "shipping_address": "123 Maple St, Austin, TX 78701"
    }
  }
}
```
  Valid order statuses: `Processing | In Transit | Delayed | Delivered | Return Requested | Cancelled`.

* **Billing Policies** (`data/policies.json`) — keyed policies, each with an `id` (e.g. `POL-001`), `title`, `summary`, `window_days`, `conditions`, and `exceptions`. Covers return, refund, shipping, cancellation, and warranty rules.

* **Tech Knowledge Base** (`data/knowledge_base.json`) — top-level `"knowledge_base"` object containing:
  * `troubleshooting` — articles keyed by ID (e.g. `KB-001`) with `symptoms`, `steps`, and `resolution_options`.
  * `escalation_paths` — contact and SLA info per team.
  * `agent_guidelines` — guidance for the tech agent.

---

## Running the Support AI

This is a Google ADK application. From the parent directory of this project folder, launch it with the ADK CLI:

```bash
# Interactive web UI
adk web

# Or run in the terminal
adk run agentic-ai-level-2-multi-agentic-integration
```

ADK discovers the agent through `__init__.py`, which imports `agent.py` and exposes `root_agent` (the `SupportCoordinator`).

### Sample Interactions

**Query:** "Where is my order #1001?"
* **OrderAgent** looks up order `1001` via `orders_tool` and reports its **In Transit** status, UPS carrier, ETA, and tracking number.

**Query:** "I want a refund for a $60 item."
* **BillingAgent** cites the relevant Policy ID (e.g. `POL-001`), confirms eligibility (≤ $100), and explains the return/refund process.

**Query:** "App crashes during checkout."
* **TechAgent** searches `knowledge_base_tool` for the matching troubleshooting article and walks the customer through the documented steps.

**Query:** "Do you have any job openings?"
* **SupportCoordinator** is uncertain about the category and escalates to a human.

---

## Implementation Details

* **Google ADK Usage**: The coordinator is an `LlmAgent` with a `sub_agents` list; ADK handles routing/delegation to the appropriate specialist natively.
* **LLM Integration**: All agents use the `gemini-2.5-flash` model (set via `GEMINI_MODEL`).
* **ADK Tools**: Each specialist owns a `FunctionTool` (`orders_tool`, `billing_tool`, `knowledge_base_tool`) that queries its JSON data file by ID or keyword.
* **Specialist outputs**: Each specialist writes its result to the shared session state under `output_key="statement_research"`.

---

## Customization & Extensions

* **Add New Agent**: Create a new `sub_agents/<name>/agent.py` with an `LlmAgent` (and any `FunctionTool`), then add it to the coordinator's `sub_agents` list in `agent.py`.
* **Improve Classification**: Refine the coordinator's `instruction` prompt or add few-shot examples.
* **Real Data Integration**: Replace the JSON files and the tool query functions with API queries or database connections.
* **UI Layer**: Use `adk web`, or wrap `root_agent` in a custom API for deployment.

---

## Testing and Observations

* Handles unknown queries gracefully by escalating to a human.
* Specialist agents enforce domain rules in their prompts (e.g. refund limit of $100, no unconfirmed delivery promises).
* Known limitation: a single query is routed to one specialist at a time.

---

## Conclusion

Project 2 shows how specialized ADK agents, coordinated by a central `LlmAgent`, can autonomously handle retail customer support. Each agent stays simple and focused, backed by a dedicated tool and data source, producing a robust and extensible system aligned with Responsible AI principles.
