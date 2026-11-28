
import os
import json
from datetime import datetime

HISTORY_FILE = os.path.join(
    "reports",
    "report_history.json"
)


def save_report_history(city, analysis, pdf_path):
    """Save a generated weather report in history."""

    os.makedirs("reports", exist_ok=True)

    history = load_report_history()

    new_report = {
        "city": city,
        "date": datetime.now().strftime("%d %B %Y"),
        "time": datetime.now().strftime("%I:%M %p"),
        "analysis": analysis,
        "pdf_path": pdf_path
    }

    history.insert(0, new_report)

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)


def load_report_history():
    """Load previously generated weather reports."""

    if not os.path.exists(HISTORY_FILE):
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return []
