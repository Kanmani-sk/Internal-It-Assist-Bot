import csv
import os
from datetime import datetime
from backend.utils.logger import get_logger

logger = get_logger(__name__)

CSV_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(CSV_DIR, exist_ok=True)
CSV_FILE = os.path.join(CSV_DIR, "chat_history.csv")

# Initialize header block if newly created
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "query", "response_time_ms", "from_cache", "answer_snippet"])

def log_query_to_csv(query: str, response_time_ms: float, from_cache: bool, answer: str):
    """Safely append metrics to local CSV datastore."""
    try:
        with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Clip answer to first 100 chars for brief metrics
            answer_clip = answer[:100].replace('\n', ' ') + "..." if len(answer) > 100 else answer.replace('\n', ' ')
            writer.writerow([
                datetime.utcnow().isoformat(),
                query,
                round(response_time_ms, 2),
                from_cache,
                answer_clip
            ])
    except Exception as e:
        logger.error(f"Failed writing metrics to CSV: {e}")
