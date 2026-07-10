"""
Generic retry helper.

Backward compatible: calling ``retry_until(condition, action, interval)`` with
the original three arguments behaves exactly as before (loops until the
condition is true). An OPTIONAL ``max_attempts`` guard was added to avoid
truly unbounded loops in new code; it defaults to ``None`` (no limit), so
existing callers are unaffected.
"""

import time

from utils.logger import get_logger

logger = get_logger(__name__)


class RetryUtils:

    @staticmethod
    def retry_until(condition_function, retry_action=None, interval=30,
                    max_attempts=None):
        attempt = 0
        while True:
            attempt += 1
            if condition_function():
                logger.info(f"Condition met after {attempt} attempt(s)")
                return True

            if max_attempts is not None and attempt >= max_attempts:
                logger.warning(
                    f"retry_until giving up after {attempt} attempt(s)"
                )
                return False

            if retry_action:
                logger.info(f"Condition not met (attempt {attempt}); retrying")
                retry_action()

            time.sleep(interval)
