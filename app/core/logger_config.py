import logging
import json
from datetime import datetime, timezone


class LoggerFormater(logging.Formatter):
    def format(self, record):
        log_record = {
            "request_time": datetime.now(timezone.utc).isoformat(),
            "logger": record.name,
            "level": record.levelname,
            "message": record.getMessage()
        }
        return json.dumps(log_record)


class SensitiveDataFilter(logging.Filter):
    def filter(self, record):
        return not any(word in record.getMessage().lower()
                       for word in ['password', 'token', 'secret'])


logger = logging.getLogger("app_logger")
logger.setLevel(logging.DEBUG)
console_handler = logging.StreamHandler()
console_handler.setFormatter(LoggerFormater())
logger.addHandler(console_handler)
