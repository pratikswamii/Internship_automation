import allure
from functools import wraps
from utils.logger import get_logger


def tc(tc_id: str, title: str):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            logger = get_logger(func.__module__)

            allure.dynamic.title(
                f"{tc_id} | {title}"
            )

            allure.dynamic.description(
                f"""
Test Case ID: {tc_id}

Test Case Title:
{title}
"""
            )

            logger.info("=" * 80)
            logger.info(f"{tc_id} | {title}")
            logger.info("=" * 80)

            return func(*args, **kwargs)

        return wrapper

    return decorator