# Electric Bus Charging Scheduler

## Overview

This project implements a scalable electric bus charging scheduler for intercity bus operations between Bengaluru and Kochi.

The system simulates electric buses traveling along a fixed corridor while sharing charging infrastructure with limited charger availability. Since chargers are constrained resources, buses may need to wait before charging. The scheduler dynamically generates charging plans, simulates charger contention, and selects schedules using heuristic optimization.

The implementation focuses heavily on:

* extensible system architecture
* operational scheduling behavior
* queue-based charging simulation
* configurable optimization weights
* modular scheduling logic
* future scalability

---

# Problem Statement

Electric buses operate along the route:

```text
Bengaluru → A → B → C → D → Kochi
```

The route contains charging stations with limited charging capacity.

The scheduler must:

* ensure buses never exceed battery range
* generate feasible charging plans
* prevent charger conflicts
* minimize charging waits
* balance operator-level fairness
* optimize overall network behavior

---

# Key Features

## Dynamic Charging Plan Generation

* Charging paths are generated dynamically
* No hardcoded charging sequences
* Battery constraints are validated automatically

## Queue-Based Charging Simulation

* Chargers are modeled as constrained resources
* Buses may queue at stations
* Wait times are calculated dynamically

## Heuristic Scheduling Engine

* Multiple candidate schedules are evaluated
* Weighted scoring selects best schedules
* Supports tunable optimization priorities

## Operator-Aware Scheduling

* Different operators may prefer different charging corridors
* Supports fleet-level fairness behavior
* Scenario-driven scheduling differences emerge naturally

## Config-Driven Architecture

* Stations configurable through JSON
* Scenarios configurable through JSON
* Easy to extend without rewriting core logic

---

# Architecture

The project is divided into multiple modular layers.

```text
Scenario JSON
        ↓
Scheduling Engine
        ↓
Charging Planner
        ↓
Queue Simulator
        ↓
Scored Schedule
        ↓
Streamlit UI
```

---

# Project Structure

```text
bus_scheduler/
│
├── app.py
├── README.md
├── requirements.txt
│
├── data/
│   ├── network.json
│   ├── scenario_1.json
│   ├── scenario_2.json
│   ├── scenario_3.json
│   ├── scenario_4.json
│   └── scenario_5.json
│
├── scheduler/
│   ├── engine.py
│   ├── planner.py
│   ├── simulator.py
│   └── models.py
│
├── services/
│   └── loader.py
│
└── utils/
    └── time_utils.py
```

---

# Core Components

## 1. Charging Planner (`planner.py`)

Responsible for:

* generating feasible charging plans
* validating battery constraints
* building dynamic station sequences
* operator-aware path prioritization

### Algorithm Used

The planner uses:

# DFS-Based Constraint-Guided Path Generation

The planner:

1. builds route checkpoints
2. traverses feasible station combinations
3. validates battery-range constraints
4. generates candidate charging plans

Example generated plans:

```text
[A, C]
[B, D]
[A, B, D]
```

These are dynamically generated from route configuration.

---

## 2. Queue Simulator (`simulator.py`)

Responsible for:

* travel simulation
* charger occupancy simulation
* wait-time calculation
* charging timelines

### Travel Time Calculation

Travel time is calculated using:

```python
travel_time = (
    distance / speed_kmph
) * 60
```

Example:

```text
100 km at 60 km/h = 100 minutes
```

---

## Wait Time Calculation

Each station maintains charger occupancy state.

Example:

```python
station_next_free = {
    "A": 21:05
}
```

Charge start time:

```python
charge_start = max(
    arrival_time,
    next_available
)
```

Wait time:

```python
wait_time = (
    charge_start
    - arrival_time
)
```

---

## 3. Scheduling Engine (`engine.py`)

Responsible for:

* evaluating candidate schedules
* heuristic scoring
* selecting best schedule
* operator fairness balancing

---

# Scheduling Strategy

The implementation uses:

# Heuristic Scheduling + Event Simulation

The scheduler does NOT use:

* MILP
* OR-Tools
* CP-SAT
* globally optimal solvers

Instead it uses:

* heuristic optimization
* discrete-event simulation
* weighted scoring

This design was intentionally chosen to prioritize:

* extensibility
* explainability
* modularity
* operational realism

---

# Weighted Optimization

Schedules are scored using:

```python
score =
    individual_weight * wait_penalty
    +
    operator_weight * operator_penalty
    +
    overall_weight * network_penalty
```

---

# Optimization Dimensions

## Individual Weight

Optimizes:

* individual bus wait time
* bus-level efficiency

## Operator Weight

Optimizes:

* fleet-level smoothness
* operator fairness

## Overall Weight

Optimizes:

* overall network efficiency
* charging stop minimization

---

# Scenario Design

The project includes five operational scenarios.

---

# Scenario 1 — Even Spacing

## Purpose

Baseline scheduling behavior.

## Characteristics

* evenly spaced departures
* minimal congestion
* stable charging behavior

## Expected Outcome

* low waits
* distributed charging
* stable schedules

---

# Scenario 2 — Bunched Start

## Purpose

Early congestion handling.

## Characteristics

* tightly clustered departures
* charger contention
* queue formation

## Expected Outcome

* moderate wait times
* queue buildup
* scheduling tradeoffs

---

# Scenario 3 — Asymmetric Load

## Purpose

Directional traffic imbalance.

## Characteristics

* more buses in one direction
* uneven station utilization

## Expected Outcome

* asymmetric congestion
* directional charging pressure

---

# Scenario 4 — Operator Heavy Fleet

## Purpose

Operator fairness optimization.

## Characteristics

* KPN dominates fleet
* moderate congestion
* operator-aware scheduling

## Expected Outcome

* operator-specific charging behavior
* fairness-aware queueing
* weight-driven scheduling differences

---

# Scenario 5 — Maximum Contention

## Purpose

Worst-case congestion simulation.

## Characteristics

* highly clustered buses
* severe charger contention

## Expected Outcome

* large queue buildup
* visible charging delays
* operational stress behavior

---

# Why Scenario Behavior Differs

The scheduler is fully dynamic.

Behavior changes emerge from:

* departure timing
* charger capacity
* operator preferences
* optimization weights
* queue simulation

The system does NOT hardcode outputs.

---

# Assumptions

The implementation intentionally uses several simplifying assumptions.

| Assumption                 | Reason                             |
| -------------------------- | ---------------------------------- |
| Fixed charging duration    | simplifies operational scheduling  |
| Deterministic travel speed | avoids traffic modeling complexity |
| Single-route topology      | aligned with assignment scope      |
| One charger per station    | creates contention realism         |
| Heuristic optimization     | prioritizes extensibility          |

---

# Why Heuristic Scheduling Was Chosen

The assignment emphasizes:

* extensibility
* evolving business rules
* explainability
* operational realism

A heuristic simulation framework was chosen because:

* rules can evolve easily
* scheduling behavior remains explainable
* architecture stays modular
* new constraints can be added incrementally

---

# Extensibility

The architecture supports future expansion without major rewrites.

Supported future extensions:

* additional stations
* multiple chargers
* graph-based routing
* multiple corridors
* dynamic charging durations
* traffic-aware ETA
* electricity pricing optimization
* heterogeneous bus fleets
* predictive congestion modeling
* globally optimal scheduling

---

# Current Limitations

Current implementation:

* uses heuristic optimization instead of exact optimization
* assumes fixed charging duration
* assumes deterministic travel speed
* uses single-route topology
* does not model traffic variability

These were intentional engineering tradeoffs to prioritize modularity and extensibility.

---

# Future Improvements

Potential future improvements include:

## Multi-Route Graph Topology

Replace linear corridor with graph-based routing.

## Dynamic Charging Curves

Support SOC-based charging duration.

## Traffic-Aware Simulation

Use dynamic travel-time estimation.

## Global Optimization

Integrate:

* OR-Tools
* CP-SAT
* MILP

for globally optimal scheduling.

## Predictive Congestion Modeling

Forecast charger congestion proactively.

---

# Running Locally

## 1. Create Virtual Environment

### Mac/Linux

```bash
python3 -m venv venv
```

### Windows

```bash
python -m venv venv
```

---

## 2. Activate Environment

### Mac/Linux

```bash
source venv/bin/activate
```

### Windows

```bash
venv\Scripts\activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Run Streamlit App

```bash
streamlit run app.py
```

---

# Streamlit UI

The application provides:

* scenario selection
* scenario visualization
* per-bus charging timelines
* per-station charging queues
* wait-time summaries
* final arrival timelines

---

# Example Operational Flow

```text
1. Load scenario
2. Generate charging plans
3. Simulate charging queues
4. Compute wait times
5. Score candidate schedules
6. Select best schedule
7. Display operational timelines
```

---

# Deployment

The application can be hosted using:

* Streamlit Community Cloud
* Render
* Railway
* Docker

Recommended deployment:

## Streamlit Community Cloud

https://share.streamlit.io

---

# Engineering Philosophy

This implementation intentionally prioritizes:

* extensibility over premature optimization
* operational realism over mathematical complexity
* modularity over tightly coupled logic
* explainability over black-box optimization

The goal was to design a scheduling system that can evolve as operational requirements grow.

---

# Conclusion

This project demonstrates:

* heuristic scheduling
* queue-based simulation
* operator-aware optimization
* dynamic charging planning
* extensible architecture
* scenario-driven operational behavior

while keeping the system modular, configurable, and scalable for future evolution.
