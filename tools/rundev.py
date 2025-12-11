import uvicorn
from roback.main import main_app  # Import your FastAPI app

if __name__ == "__main__":
    uvicorn.run(main_app, host="0.0.0.0", port=8000, reload=True)

