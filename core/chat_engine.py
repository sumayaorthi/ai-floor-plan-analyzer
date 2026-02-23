import re


class ChatEngine:

    def __init__(self):
        pass

    def respond(self, question: str, rooms: list, project_total: float) -> str:
        question = question.lower().strip()

        if not rooms:
            return "No rooms have been analyzed yet."

        # Helper safe getters
        def safe_area(room):
            return room.get("area_m2") if room.get("area_m2") is not None else 0

        def safe_label(room):
            return room.get("label") if room.get("label") else "Unnamed Room"

        # Number of rooms
        if "how many" in question and "room" in question:
            return f"{len(rooms)} rooms were detected in this floor plan."

        # Total cost
        if "total cost" in question or "project cost" in question:
            return f"The total estimated project cost is {round(project_total, 2)}."

        # Largest room
        if "largest" in question or "biggest" in question:
            largest = max(rooms, key=safe_area)
            return (
                f"The largest room is {safe_label(largest)} "
                f"with an area of {round(safe_area(largest), 2)} m²."
            )

        # Smallest room
        if "smallest" in question:
            smallest = min(rooms, key=safe_area)
            return (
                f"The smallest room is {safe_label(smallest)} "
                f"with an area of {round(safe_area(smallest), 2)} m²."
            )

        # Average area
        if "average" in question:
            total_area = sum(safe_area(r) for r in rooms)
            avg = total_area / len(rooms)
            return f"The average room area is {round(avg, 2)} m²."

        # Rooms under X m²
        match = re.search(r"under (\d+(\.\d+)?)", question)
        if match:
            threshold = float(match.group(1))
            filtered = [r for r in rooms if safe_area(r) < threshold]
            if not filtered:
                return f"No rooms are under {threshold} m²."
            names = ", ".join(safe_label(r) for r in filtered)
            return f"Rooms under {threshold} m²: {names}."

        # Fallback
        return (
            "I can answer questions about:\n"
            "- Room count\n"
            "- Largest or smallest room\n"
            "- Average room area\n"
            "- Rooms under a certain size\n"
            "- Total project cost"
        )