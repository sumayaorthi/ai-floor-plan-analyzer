class CostEngine:
    def __init__(self):
        pass

    def calculate_costs(
        self,
        rooms: list,
        cost_per_m2: float = None,
        wall_cost_per_meter: float = None
    ):
        """
        Calculate cost estimation for detected rooms.

        Adds:
        - room_cost
        - wall_cost
        - total_cost per room
        - project_total

        Returns:
        {
            "rooms": updated_rooms,
            "project_total": total_cost
        }
        """

        project_total = 0

        for room in rooms:

            room_cost = 0
            wall_cost = 0

            if cost_per_m2 and room.get("area_m2"):
                room_cost = room["area_m2"] * cost_per_m2

            if wall_cost_per_meter and room.get("perimeter_m"):
                wall_cost = room["perimeter_m"] * wall_cost_per_meter

            total_room_cost = room_cost + wall_cost

            room["room_cost"] = round(room_cost, 2)
            room["wall_cost"] = round(wall_cost, 2)
            room["total_cost"] = round(total_room_cost, 2)

            project_total += total_room_cost

        return {
            "rooms": rooms,
            "project_total": round(project_total, 2)
        }