import logging
import watchtower
from uuid import uuid4
from datetime import datetime
import inspect


class LogTemplate:
    def __init__(self):
        self.timestamp = str(datetime.now())
        self.produceruid = "ProdA"
        self.UID = str(uuid4())
        self.subsection = inspect.stack()[1].function
        self.level = "INFO"  # {'INFO', 'WARN', 'ERROR'}
        self.message = ""

    def __str__(self):
        return f"{self.timestamp} : {self.subsection} {self.level} {self.message}"

    def to_json(self):
        return {
            "timestamp": self.timestamp,
            "produceruid": self.produceruid,
            "subsection": self.subsection,
            "level": self.level,
            "message": self.message,
            "UID": self.UID,
        }


class CustomFormatter(logging.Formatter):
    def __init__(self, fmt=None, datefmt=None, style="%", special_data=""):
        super().__init__(fmt, datefmt, style)
        self.special_data = special_data

    def format(self, record):
        record.special_data = self.special_data
        # Get the caller frame info, excluding logging calls
        frame = inspect.currentframe()
        while frame:
            if frame.f_code.co_name not in (
                "_log",
                "log",
                "info",
                "callHandlers",
                "emit",
                "handle",
                "format",
                "warning",
                "error",
                "exception",
                "critical",
                "debug",
            ):
                if frame.f_globals.get("__name__") != __name__:
                    caller_frame = frame
                    break
            frame = frame.f_back

        if frame:
            record.caller_module = caller_frame.f_globals["__name__"]
            record.caller_function = caller_frame.f_code.co_name
            record.caller_lineno = caller_frame.f_lineno
        else:
            record.caller_module = "Unknown"
            record.caller_function = "Unknown"
            record.caller_lineno = 0

        # Format the record using the parent class format method
        return super().format(record)


def setupLogging(special_data=""):
    log_format = "%(asctime)s - %(levelname)s - %(caller_module)s.%(caller_function)s:%(caller_lineno)d - \
        %(message)s [%(special_data)s]"
    date_format = "%Y-%m-%d %H:%M:%S"

    # Create a custom formatter
    formatter = CustomFormatter(
        fmt=log_format, datefmt=date_format, special_data=special_data
    )

    # Create file handler
    file_handler = logging.FileHandler("/var/log/roback.log")
    file_handler.setFormatter(formatter)

    # Create loggers
    file_logger = logging.getLogger("file_logger")
    file_logger.setLevel(logging.INFO)
    file_logger.addHandler(file_handler)
    file_logger.propagate = False

    # Create root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(file_handler)


def setupLogging_Cloudwatch(special_data=""):
    log_format = "%(asctime)s - %(levelname)s - %(caller_module)s.%(caller_function)s:%(caller_lineno)d - \
        %(message)s [%(special_data)s]"
    date_format = "%Y-%m-%d %H:%M:%S"
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger()
    logger.addHandler(watchtower.CloudWatchLogHandler(log_group="/aws/lambda/roback"))
    logger.info("This is a test log message from setupLogging_Cloudwatch().")


def lgf(msg, level="info"):
    mylogger = logging.getLogger("file_logger")
    mylogger.setLevel(logging.INFO)
    if level == "info":
        mylogger.info(msg)
    elif level == "warn":
        mylogger.warn(msg)
    elif level == "error":
        mylogger.error(msg)
    elif level == "debug":
        mylogger.debug(msg)
    else:
        mylogger.info(msg)
