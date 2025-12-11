import signal
import os
import uvicorn
from mangum import Mangum
from fastapi import FastAPI

# My stuff
from roback.appLogging import setupLogging_Cloudwatch
from roback.appLogging import lgf as flog
from roback.database.database import get_engine
from roback.database.database import Base
from roback.appconfig import signal_handler1
from roback.appconfig import setup_roback_env
from roback import endpoints_users
from roback import endpoints_objects

# Signal handler setup
signal.signal(signal.SIGTERM, signal_handler1)

# Initialize FastAPI app
main_app = FastAPI()
main_app.include_router(endpoints_users.router)
main_app.include_router(endpoints_objects.router)

# Mangum handler for Lambda
handler = Mangum(app=main_app)

def run_http_server():
    """Run the application in 'dev' mode using Uvicorn."""
    run_env = os.getenv("ROBACK_ENV", "dev")  # Default to 'dev'
    setup_config = setup_roback_env(run_env)

    flog(f"Main: Running in {run_env} mode")
    flog(f"Host: {setup_config['surlhttp_host']}, Port: {setup_config['surlhttp_port']}")

    # Initialize database (if necessary)
    engine = get_engine()
    Base.metadata.create_all(engine)

    # Run the Uvicorn server for local development
    uvicorn.run(
        "main:main_app",
        host=setup_config["surlhttp_host"],
        port=setup_config["surlhttp_port"],
        log_level="debug",
#        reload_dirs=["roback"],
#        reload=True,
    )

if __name__ == "__main__":
    # Run the development server
    run_http_server()
