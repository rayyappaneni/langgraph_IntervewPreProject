# Interview Preparation Professional -- Learn LangGraph Step by Step

A beginner-friendly project to learn the LangGraph framework by building a Interview preparation expert/professional.

---

## Understanding LangGraph Through the Tiffin Box Analogy

Before diving into code, let us understand how LangGraph works using the **Tiffin Box** (Indian lunch box) analogy.

A tiffin box has multiple compartments. Imagine a kitchen where 3 cooks prepare different compartments at the same time (parallel), a supervisor checks the quality (conditional), and either packs it for delivery or sends it back for fixing.

LangGraph works the same way -- but instead of food, we pass **data (state)** through **nodes (functions)** connected by **edges (arrows)**.

```
    THE TIFFIN BOX ANALOGY FOR LANGGRAPH
    =====================================

    Think of LangGraph as a kitchen assembly line:

    +----------------------------------------------------------+
    |                                                          |
    |   TIFFIN BOX = STATE (Pydantic Model)                   |
    |   The box travels through the kitchen.                   |
    |   Each station fills one compartment.                    |
    |                                                          |
    |   +-------------+  +-------------+  +-------------+     |
    |   | Compartment |  | Compartment |  | Compartment |     |
    |   |   (rice)    |  |   (curry)   |  |   (salad)   |     |
    |   +-------------+  +-------------+  +-------------+     |
    |                                                          |
    +----------------------------------------------------------+

    NODES = Kitchen Stations (each does one job)
    EDGES = Conveyor belts connecting stations
    PARALLEL NODES = Multiple cooks working at the same time
    CONDITIONAL EDGE = Supervisor deciding: "Pack it or fix it?"

    How data flows:

    [Customer Order]                         <-- START node
          |
          v
    +-----------+
    | Take Order|                            <-- Node 1
    +-----------+
          |
     _____|_____________________
    |            |              |
    v            v              v
  +------+   +-------+   +-------+
  | Rice |   | Curry |   | Salad |           <-- Parallel Nodes
  +------+   +-------+   +-------+              (Fan-Out)
    |            |              |
    |____________|______________|
                 |
                 v                               (Fan-In)
         +--------------+
         | Quality Check|                    <-- Decision Node
         +--------------+
                 |
           ______|______
          |             |
     [PASS]         [FAIL]                   <-- Conditional Edge
          |             |
          v             v
    +----------+   +----------+
    |  Pack    |   |   Fix    |--+
    |  Tiffin  |   |   Meal   |  |
    +----------+   +----------+  |
          |             |        |
          v             +--------+           <-- Loop (retry)
        [END]


    KEY LANGGRAPH CONCEPTS:
    -----------------------
    1. STATE    = The tiffin box itself (holds all data)
    2. NODE     = A kitchen station (a function that does one thing)
    3. EDGE     = A conveyor belt (connects one node to the next)
    4. PARALLEL = Multiple stations working at the same time
    5. FAN-IN   = Waiting for all parallel stations to finish
    6. CONDITIONAL EDGE = A supervisor deciding the next step
```

---

## Our Project: Interview preparation expert/professional

Now we apply the same pattern to a real use case. A user enters a job role and preparedness, and the system runs parallel checks, then gives the preparation plan for interview.

```
    Interview preparation expert/professional -- GRAPH ARCHITECTURE
    ================================================

              +------------------+
              |      START       |
              +--------+---------+
                       |
              +--------v---------+
              | receive_request   |     User enters the job role and preparedness.
              +--------+---------+     System acknowledges the request.
                       |
          _____________|_______________
         |             |               |
         v             v               v
  +------------------+  +-----------+  +----------------+
  | Provide Technical|  | Behaviorial || Confidence     |
  | topics           |  | Topics      || tips           |
  +------------------+  +-----------+  +----------------+    Each node writes to
         |             |               |              its own state field.
         |_____________|_______________|              No conflicts.
                       |
              +--------v---------+
              | Preparation      |                    FAN-IN:
              | plan             |                    Waits for all 3 checks.
              +--------+---------+                    Reads all results.
                       |                              Decides: Quick or Deep?
                 ______|______
                |             |
          [QUICK]          [DEEP]                    CONDITIONAL EDGE:
                |             |                       route_after_decision()
                v             v                       returns "reorder" or "report"
         +------------+ +---------------+
         |1 Hr prep   | | 3 Hr prep      |
         | Plan       | | Plan           |
         +-----+------+ +-------+------+
               |                 |
               v                 v
             [END]             [END]


    STATE FIELDS (Pydantic Model):
    ================================
    Role_name                        --> Input: what medicine to check
    Technical Topics                 --> Filled by: check_stock_level
    Behavioral topics                --> Filled by: check_expiry_dates
    Confidence level building tips    --> Filled by: check_supplier_availability
    Deep Planner      --> Filled by: Preparedness
    Quick planner     --> Filled by: Preparedness
    final_report       --> Filled by: Deep planner or Quick planner
    messages           --> Accumulated by ALL nodes (uses operator.add)
```

---

## How LangGraph State Works

```
    HOW STATE FLOWS THROUGH THE GRAPH
    ===================================

    Initial State (before graph runs):
    +-----------------------------------+
    | User_role: "RPA Developer & Moderaly prepared"|
    | technical_suggestion: str = ""                |
    | behavioral_suggestion: str = ""               |
    | confidence_suggestion: str = ""               |
    | needs_deep_session: bool = False              | 
    | practice_reason: str = ""                     |
    | final_suggestion: str = ""                    |
    | messages: []                                  |
    +-----------------------------------------------+
                    |
                    v
        [receive_request runs]
                    |
                    v
    After receive_request:
    +-----------------------------------+
    |User_role: "RPA Developer & Moderaly prepared"|  <-- unchanged
    | technical_suggestion: str = ""               |  <-- not yet filled
    | behavioral_suggestion: str = ""              |  <-- not yet filled
    |  confidence_suggestion: str = ""             |  <-- not yet filled
    | messages: ["[receive_request]..."]           |  <-- appended
    +----------------------------------------------+
                    |
        ____________|____________
       |            |            |
       v            v            v
    [3 parallel nodes run, each fills ONE field]
                    |
                    v
    After parallel nodes:
    +---------------------------------------------------+
    | Technical Topics: "UiPath RE Framework"            |   
    | Behavioral Topics: "As a Leader"                   |   
    | Confidence tips  : "Be confident while answering"  |   
    | messages: [..., Tecnical, Behaviorial,             |  <-- all 3 appended (operator.add)
    |            confidence messages]                    |
    +----------------------------------------------------+
                    |
                    v
    After Quick or Deep Plan decission:
    +-----------------------------------+
    | needs_Deep: True                  |  <-- decision made
    | decision_reason: "Deep        "   |  <-- reason captured
    +-----------------------------------+
                    |
           [conditional edge]
           needs_reorder = True
                    |
                    v
    After place_reorder:
    +-----------------------------------------+
    | final_report: "Deep - 3 hrs prep plan.."|  <-- final output
    +-----------------------------------------+
```

---

## Setup and Run

### Prerequisites
- Python 3.10 or higher
- An OpenAI API key

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/NisargKadam/langgraph_framework.git
cd langgraph_framework

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up your API key
cp .env.example .env
# Edit .env and add your OpenAI API key

# 5. Run the inventory check
python interview_prep_pro.py
```




## Key Takeaways for Beginners

1. **State is just a data class** -- Define what data your graph needs using Pydantic fields with defaults.

2. **Nodes are just functions** -- Each function takes state, does one thing, returns a dict of updated fields.

3. **Parallel is automatic** -- Add multiple edges from one node to many, and LangGraph runs them in parallel.

4. **Conditional edges need a routing function** -- Write a function that returns a string key, map keys to node names.

5. **The graph is just a flowchart** -- You define it in code the same way you would draw it on paper.
