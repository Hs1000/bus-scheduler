import json

from models.bus import Bus
from utils.time_utils import time_to_minutes

class ScenarioLoader:

    @staticmethod
    def load_network(path: str):
        with open(path, "r") as f:
            return json.load(f)

    @staticmethod
    def load_scenario(path: str):
        with open(path, "r") as f:
            data = json.load(f)

        buses = []

        for bus in data["buses"]:
            buses.append(
                Bus(
                    bus_id=bus["bus_id"],
                    operator=bus["operator"],
                    direction=bus["direction"],
                    departure_time=time_to_minutes(bus["departure_time"])
                )
            )

        data["buses"] = buses

        return data
