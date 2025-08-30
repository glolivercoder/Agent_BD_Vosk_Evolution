import logging
from logging.handlers import RotatingFileHandler
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler('logs/agent_logs.log', maxBytes=5*1024*1024, backupCount=5),  # 5MB max, keep 5 backups
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

from fastapi import FastAPI
from api.endpoints import router as api_router

app = FastAPI()

app.include_router(api_router)

logger.info("Agent_BD_Vosk_Evolution application started.")

@app.get("/")
def read_root():
    logger.info("Root endpoint accessed.")
    return {"message": "Agent_BD_Vosk_Evolution is running."}