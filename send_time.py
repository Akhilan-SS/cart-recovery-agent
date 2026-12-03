
from datetime import datetime, timedelta


def predict_send_time(activity_hours, current_time=None):
    """
    Recommend the next customer activity hour.

    Uses historical activity hours as a simple
    heuristic, not a trained prediction model.
    """

    if not isinstance(activity_hours, list) or not activity_hours:
        return {
            "success": False,
            "message": "Customer activity history unavailable."
        }

    # Validate activity hours
    if any(
        isinstance(hour, bool)
        or not isinstance(hour, int)
        or not 0 <= hour <= 23
        for hour in activity_hours
    ):
        return {
            "success": False,
            "message": "Invalid customer activity history."
        }

    if current_time is None:
        current_time = datetime.now().astimezone()

    # Remove duplicate activity hours
    unique_hours = sorted(set(activity_hours))

    # Find the next suitable activity hour today
    future_hours = [
        hour for hour in unique_hours
        if hour > current_time.hour
    ]

    if future_hours:
        recommended_hour = future_hours[0]

        recommended_time = current_time.replace(
            hour=recommended_hour,
            minute=0,
            second=0,
            microsecond=0
        )

    else:
        # Schedule the earliest activity hour tomorrow
        recommended_hour = unique_hours[0]

        recommended_time = (
            current_time + timedelta(days=1)
        ).replace(
            hour=recommended_hour,
            minute=0,
            second=0,
            microsecond=0
        )

    return {
        "success": True,
        "recommended_hour": recommended_hour,
        "recommended_send_time": recommended_time.isoformat(),
        "basis": "Historical customer activity hours"
    }
