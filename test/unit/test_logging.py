import logging
from uuid import uuid4
import pytest


@pytest.fixture(scope="module", autouse=True)
def setup_and_teardown():
    #    setupLogging(special_data='Test')

    yield ()

    print("setup_and_teardown - in teardown")


@pytest.fixture(autouse=True)
def configure_logging():
    original_handlers = logging.root.handlers[:]
    original_level = logging.root.level
    original_logger_dict = logging.root.manager.loggerDict.copy()

    yield

    logging.root.handlers = original_handlers
    logging.root.setLevel(original_level)
    logging.root.manager.loggerDict = original_logger_dict


def test_file_logger(caplog):
    from roback.appLogging import setupLogging

    setupLogging(special_data="Testing file_logger")

    logger = logging.getLogger("foo.bar")
    message = "Test message with foo.bar arg to getLogger"
    logger.info(message)
    assert message in caplog.text
    caplog.clear()


def test_lgf():
    from roback.appLogging import lgf, setupLogging

    setupLogging(special_data="Testing lgf")
    uid = uuid4()
    msg = f"Test Message : lgf() : uuid={str(uid)}"
    lgf(msg, level="info")
    with open("/var/log/roback.log", "r") as f:
        content = f.read()
        assert str(uid) in content
