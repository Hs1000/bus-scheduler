import streamlit as st

from services.loader import ScenarioLoader
from scheduler.engine import SchedulingEngine
from utils.time_utils import minutes_to_time


st.set_page_config(
    page_title="Bus Charging Scheduler",
    layout="wide"
)

st.title("🚌 Bus Charging Scheduler")

scenario_files = {
    "Scenario 1 — Even Spacing": "data/scenario_1.json",
    "Scenario 2 — Bunched Start": "data/scenario_2.json",
    "Scenario 3 — Asymmetric Load": "data/scenario_3.json",
    "Scenario 4 — Operator Heavy": "data/scenario_4.json",
    "Scenario 5 — Worst Case Convergence": "data/scenario_5.json"
}

selected_scenario = st.selectbox(
    "Choose Scenario",
    list(scenario_files.keys())
)

network = ScenarioLoader.load_network(
    "data/network.json"
)

scenario = ScenarioLoader.load_scenario(
    scenario_files[selected_scenario]
)

weights = scenario["weights"]

st.subheader("Scenario Configuration")

st.json({
    "Weights": weights,
    "Battery Range": network["battery_range_km"],
    "Charge Duration": network["charge_duration_minutes"],
    "Stations": [
        station["station_id"]
        for station in network["stations"]
    ]
})

st.header("Scenario Input")

scenario_rows = []

for bus in scenario["buses"]:

    scenario_rows.append({
        "Bus": bus.bus_id,
        "Operator": bus.operator,
        "Direction": bus.direction,
        "Departure": minutes_to_time(
            bus.departure_time
        )
    })

st.dataframe(
    scenario_rows,
    use_container_width=True
)

engine = SchedulingEngine(
    network=network,
    weights=weights
)

results = engine.run(
    scenario["buses"]
)

st.header("Bus Summary")

summary_rows = []

for result in results:

    summary_rows.append({
        "Bus": result["bus_id"],
        "Total Wait (mins)": result["total_wait"],
        "Final Arrival": result["final_arrival"]
    })

st.dataframe(
    summary_rows,
    use_container_width=True
)

st.header("Per Bus Timeline")

bus_rows = []

for result in results:

    for event in result["events"]:

        bus_rows.append({
            "Bus": result["bus_id"],
            "Station": event["station"],
            "Arrival": event["arrival"],
            "Wait": event["wait"],
            "Charge Start": event["charge_start"],
            "Charge End": event["charge_end"],
            "Final Arrival": result["final_arrival"]
        })

st.dataframe(
    bus_rows,
    use_container_width=True
)

st.header("Per Station View")

station_rows = []

for result in results:

    for event in result["events"]:

        station_rows.append({
            "Station": event["station"],
            "Bus": result["bus_id"],
            "Arrival": event["arrival"],
            "Charge Start": event["charge_start"],
            "Charge End": event["charge_end"]
        })

station_rows = sorted(
    station_rows,
    key=lambda row: (
        row["Station"],
        row["Charge Start"]
    )
)

st.dataframe(
    station_rows,
    use_container_width=True
)