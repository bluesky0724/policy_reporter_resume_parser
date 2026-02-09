import logging
import os


def configure_logging(level: str | None = None) -> None:
    """Configure package logging.

    The library never forces global config by default; call this from CLI/apps.
    """
    level = (level or os.getenv("LOG_LEVEL") or "INFO").upper()
    logging.basicConfig(
        level=getattr(logging, level, logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )
