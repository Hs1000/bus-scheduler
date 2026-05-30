from collections import defaultdict

from scheduler.planner import (
    ChargingPlanner
)

from scheduler.simulator import (
    ScheduleSimulator
)


class SchedulingEngine:

    def __init__(
        self,
        network,
        weights
    ):

        self.network = network

        self.weights = weights

        self.planner = ChargingPlanner(
            network
        )

        self.simulator = ScheduleSimulator(
            network
        )

        self.global_station_state = {

            station["station_id"]: 0

            for station in network[
                "stations"
            ]
        }

        self.operator_waits = defaultdict(
            int
        )

    def score_schedule(
        self,
        result
    ):

        operator = result[
            "operator"
        ]

        current_operator_wait = (
            self.operator_waits[
                operator
            ]
        )

        individual_penalty = (
            result["total_wait"]
        )

        operator_penalty = (
            current_operator_wait
            + result["total_wait"]
        )

        charging_stop_penalty = (
            len(result["events"]) * 5
        )

        total_score = (

            self.weights["individual"]
            * individual_penalty

            +

            self.weights["operator"]
            * operator_penalty

            +

            self.weights["overall"]
            * charging_stop_penalty
        )

        return total_score

    def run(
        self,
        buses
    ):

        schedules = []

        sorted_buses = sorted(
            buses,
            key=lambda bus:
                bus.departure_time
        )

        for bus in sorted_buses:

            candidate_plans = (

                self.planner
                .generate_candidate_plans(

                    direction=bus.direction,

                    operator=bus.operator
                )
            )

            if not candidate_plans:

                print(
                    f"No valid plans "
                    f"for {bus.bus_id}"
                )

                continue

            best_schedule = None

            best_score = float("inf")

            best_station_state = None

            for plan in candidate_plans:

                try:

                    result = (
                        self.simulator.simulate(
                            bus,
                            plan,
                            self.global_station_state
                        )
                    )

                    schedule_score = (
                        self.score_schedule(
                            result
                        )
                    )

                    if (
                        schedule_score
                        < best_score
                    ):

                        best_score = (
                            schedule_score
                        )

                        best_schedule = result

                        best_station_state = (
                            result[
                                "updated_station_state"
                            ]
                        )

                except Exception as error:

                    print(
                        f"Simulation failed "
                        f"for {bus.bus_id}: "
                        f"{error}"
                    )

            if best_schedule is None:

                print(
                    f"No feasible schedule "
                    f"selected for "
                    f"{bus.bus_id}"
                )

                continue

            self.global_station_state = (
                best_station_state
            )

            self.operator_waits[
                best_schedule[
                    "operator"
                ]
            ] += best_schedule[
                "total_wait"
            ]

            schedules.append({

                "bus_id":
                    best_schedule[
                        "bus_id"
                    ],

                "operator":
                    best_schedule[
                        "operator"
                    ],

                "events":
                    best_schedule[
                        "events"
                    ],

                "total_wait":
                    best_schedule[
                        "total_wait"
                    ],

                "final_arrival":
                    best_schedule[
                        "final_arrival"
                    ]
            })

        return schedules


