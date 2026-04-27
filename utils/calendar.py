from db.schemas import OccupancyItem


def occupancy_to_text(items: list[OccupancyItem]) -> str:
    return "\n".join(f"{item.date}: {item.status} ({item.seats_left} left)" for item in items)
