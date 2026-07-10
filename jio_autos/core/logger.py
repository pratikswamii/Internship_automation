import logging
from pathlib import Path

log_dir = Path("reports/logs")
log_dir.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(log_dir / "execution.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("jio_auto")
