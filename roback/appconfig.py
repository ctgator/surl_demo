import os
import signal
from sqlalchemy import Enum

approot = os.path.dirname(os.path.abspath(__file__))

DAEMON_MODE = True

# JSON Web Token Secret
json_secret = "ef9c56af0d6e5f32c763228038a2491b7ec33325412dba8d6be0faee92bb029a"


# One signal handler for all processes - for now
def signal_handler1(signum, frame=str(__name__)):
    signame = signal.Signals(signum).name
    #    print(f"{frame} : signal handler called with signal {signame} ({signum})")
    print(f"Signal Handler called with signal {signame} ({signum})")
    print("Exiting...")
    exit(2)


surl_valid_user_groups = {"admin": 0, "user": 1, "guest": 2, "disabled": 3}


def setup_roback_env(roback_env="dev"):
    returnDict = {}
    if roback_env == "dev":
        returnDict["surlhttp_host"] = "homepy.org"
        returnDict["surlhttp_port"] = 5000
    elif (
        roback_env == "container"
    ):  # Dropping TLS (HTTPS) as this will be managed by the reverse proxy
        returnDict["surlhttp_host"] = "homepy.org"
        returnDict["surlhttp_port"] = 5000
    elif roback_env == "prod":
        returnDict["surlhttp_host"] = "192.168.86.34"
        returnDict["surlhttp_port"] = 5000
    else:
        returnDict["surlhttp_host"] = "not used"
        returnDict["surlhttp_port"] = "not used"
    # SSL setup
    # ssl_context_config = {
    #    "certfile": ssl_cert_file,
    #    "keyfile": ssl_key_file,
    #    "cert_reqs": ssl.CERT_REQUIRED,
    #    "ca_certs": os.path.join(approot, ".security/cert.pem")
    # }
    return returnDict


class ObjectStatus(Enum):
    EMPTY_OBJECT = 00
    UPLOADED_OBJECT = 10
    VALIDATED_OBJECT = 20
    STORED_OBJECT = 30
    DELETED_OBJECT = 40


# Password hashing
pwd_context_config = {"schemes": ["bcrypt"], "deprecated": "auto"}
