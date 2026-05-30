import copy

from utils.time_utils import (
    minutes_to_time
)


class ScheduleSimulator:

    def __init__(self, network):

        self.network = network

        self.speed_kmph = network[
            "speed_kmph"
        ]

        self.charge_duration = network[
            "charge_duration_minutes"
        ]

        self.station_distance_map = {

            station["station_id"]:
                station[
                    "distance_from_start"
                ]

            for station in network[
                "stations"
            ]
        }

        self.total_distance = max(
            self.station_distance_map.values()
        )

        self.base_station_state = {

            station["station_id"]: 0

            for station in network[
                "stations"
            ]
        }

    def travel_minutes(
        self,
        distance_km
    ):

        return int(
            (
                distance_km
                / self.speed_kmph
            ) * 60
        )

    def simulate(
        self,
        bus,
        charging_plan,
        global_station_state
    ):

        local_station_state = copy.deepcopy(
            global_station_state
        )

        current_time = (
            bus.departure_time
        )

        total_wait = 0

        charging_events = []

        if bus.direction == "forward":

            current_position = 0

        else:

            current_position = (
                self.total_distance
            )

        for station in charging_plan:

            station_position = (
                self.station_distance_map[
                    station
                ]
            )

            segment_distance = abs(
                station_position
                - current_position
            )

            travel_time = (
                self.travel_minutes(
                    segment_distance
                )
            )

            arrival_time = (
                current_time
                + travel_time
            )

            next_available = (
                local_station_state[
                    station
                ]
            )

            charge_start = max(
                arrival_time,
                next_available
            )

            wait_time = (
                charge_start
                - arrival_time
            )

            charge_end = (
                charge_start
                + self.charge_duration
            )

            local_station_state[
                station
            ] = charge_end

            total_wait += wait_time

            charging_events.append({

                "station": station,

                "arrival":
                    minutes_to_time(
                        arrival_time
                    ),

                "wait": wait_time,

                "charge_start":
                    minutes_to_time(
                        charge_start
                    ),

                "charge_end":
                    minutes_to_time(
                        charge_end
                    )
            })

            current_time = charge_end

            current_position = (
                station_position
            )

        if bus.direction == "forward":

            remaining_distance = abs(
                self.total_distance
                - current_position
            )

        else:

            remaining_distance = abs(
                current_position
                - 0
            )

        final_travel_time = (
            self.travel_minutes(
                remaining_distance
            )
        )

        final_arrival_time = (
            current_time
            + final_travel_time
        )

        return {

            "bus_id": bus.bus_id,

            "operator": bus.operator,

            "events": charging_events,

            "total_wait": total_wait,

            "final_arrival":
                minutes_to_time(
                    final_arrival_time
                ),

            "updated_station_state":
                local_station_state
        }
