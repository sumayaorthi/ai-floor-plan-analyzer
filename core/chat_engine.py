import re


class ChatEngine:

    def respond(self, question, rooms, project_total):

        question = question.lower().strip()

        if not rooms:
            return "No room data available yet."

        # -------- ROOM COUNT --------
        if any(k in question for k in [
            "how many", "room count", "number of rooms", "total rooms"
        ]):
            return f"There are {len(rooms)} detected spaces in this floor plan."

        # -------- TOTAL COST --------
        if any(k in question for k in [
            "total cost", "project cost", "overall cost"
        ]):
            return f"The total estimated project cost is {round(project_total, 2)}."

        # -------- LARGEST ROOM --------
        if any(k in question for k in [
            "largest", "biggest", "maximum area"
        ]):
            largest = max(rooms, key=lambda r: r.get("area_m2", 0))
            return (
                f"The largest space is '{largest.get('label', 'Unnamed')}' "
                f"with an area of {round(largest.get('area_m2', 0), 2)} m²."
            )

        # -------- SMALLEST ROOM --------
        if any(k in question for k in [
            "smallest", "minimum area"
        ]):
            smallest = min(rooms, key=lambda r: r.get("area_m2", 0))
            return (
                f"The smallest space is '{smallest.get('label', 'Unnamed')}' "
                f"with an area of {round(smallest.get('area_m2', 0), 2)} m²."
            )

        # -------- MOST EXPENSIVE ROOM --------
        if any(k in question for k in [
            "most expensive", "highest cost", "costs the most"
        ]):
            most_expensive = max(rooms, key=lambda r: r.get("total_cost", 0))
            return (
                f"The most expensive space is '{most_expensive.get('label', 'Unnamed')}' "
                f"with a total cost of {round(most_expensive.get('total_cost', 0), 2)}."
            )

        # -------- AVERAGE AREA --------
        if "average" in question and "area" in question:
            avg_area = sum(r.get("area_m2", 0) for r in rooms) / len(rooms)
            return f"The average room area is {round(avg_area, 2)} m²."

        # -------- ROOMS UNDER X SIZE --------
        if "under" in question:
            try:
                numbers = [
                    float(word.replace("m2", ""))
                    for word in question.split()
                    if word.replace(".", "", 1).isdigit()
                ]
                if numbers:
                    value = numbers[0]
                    small_rooms = [
                        r for r in rooms if r.get("area_m2", 0) < value
                    ]
                    return f"{len(small_rooms)} rooms are under {value} m²."
            except:
                pass

        # -------- COST EXPLANATION --------
        if "why" in question and "cost" in question:
            return (
                "Room costs are calculated as:\n"
                "- Area (m² × cost per m²)\n"
                "- Wall perimeter (meters × wall cost per meter)"
            )

        return (
            "I can help with:\n"
            "- Room count\n"
            "- Largest / smallest room\n"
            "- Most expensive space\n"
            "- Average room size\n"
            "- Total project cost\n"
            "Try asking: 'Which room is the largest?'"
        )