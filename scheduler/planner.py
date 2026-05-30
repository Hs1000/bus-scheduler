class ChargingPlanner:

    def __init__(self, network):

        self.network = network

        self.max_range = network[
            "battery_range_km"
        ]

        self.total_distance = network[
            "total_route_distance_km"
        ]

        self.stations = sorted(
            network["stations"],
            key=lambda station:
                station["distance_from_start"]
        )

    def build_checkpoints(
        self,
        direction
    ):

        checkpoints = [
            ("START", 0)
        ]

        for station in self.stations:

            checkpoints.append(
                (
                    station["station_id"],
                    station[
                        "distance_from_start"
                    ]
                )
            )

        checkpoints.append(
            (
                "END",
                self.total_distance
            )
        )

        if direction == "backward":

            reversed_points = []

            for name, distance in reversed(
                checkpoints
            ):

                reversed_points.append(
                    (
                        name,
                        self.total_distance
                        - distance
                    )
                )

            return reversed_points

        return checkpoints

    def generate_candidate_plans(
        self,
        direction="forward",
        operator=None
    ):

        checkpoints = self.build_checkpoints(
            direction
        )

        valid_paths = []

        self.dfs(
            checkpoints=checkpoints,
            current_index=0,
            current_path=[],
            valid_paths=valid_paths
        )

        cleaned_paths = []

        for path in valid_paths:

            stations_only = []

            for node in path:

                if node[0] not in [
                    "START",
                    "END"
                ]:

                    stations_only.append(
                        node[0]
                    )

            if len(stations_only) > 0:

                cleaned_paths.append(
                    stations_only
                )

        prioritized_paths = (
            self.apply_operator_bias(
                cleaned_paths,
                operator
            )
        )

        return prioritized_paths

    def dfs(
        self,
        checkpoints,
        current_index,
        current_path,
        valid_paths
    ):

        current_node = checkpoints[
            current_index
        ]

        current_distance = current_node[1]

        if current_node[0] == "END":

            valid_paths.append(
                current_path.copy()
            )

            return

        for next_index in range(
            current_index + 1,
            len(checkpoints)
        ):

            next_node = checkpoints[
                next_index
            ]

            next_distance = next_node[1]

            segment_distance = abs(
                next_distance
                - current_distance
            )

            if (
                segment_distance
                <= self.max_range
            ):

                current_path.append(
                    next_node
                )

                self.dfs(
                    checkpoints,
                    next_index,
                    current_path,
                    valid_paths
                )

                current_path.pop()

    def apply_operator_bias(
        self,
        paths,
        operator
    ):

        if operator == "kpn":

            preferred = [
                "A",
                "C"
            ]

            preference_multiplier = 4

        elif operator == "freshbus":

            preferred = [
                "B",
                "D"
            ]

            preference_multiplier = 2

        elif operator == "flixbus":

            preferred = [
                "B",
                "C"
            ]

            preference_multiplier = 2

        else:

            preferred = []

            preference_multiplier = 1

        scored_paths = []

        for path in paths:

            preference_score = 0

            for station in path:

                if station in preferred:

                    preference_score += (
                        preference_multiplier
                    )

            shorter_path_bonus = (
                10 - len(path)
            )

            total_score = (
                preference_score
                + shorter_path_bonus
            )

            scored_paths.append(
                (
                    total_score,
                    path
                )
            )

        scored_paths.sort(
            key=lambda item: item[0],
            reverse=True
        )

        prioritized_paths = [

            item[1]

            for item in scored_paths
        ]

        return prioritized_paths



