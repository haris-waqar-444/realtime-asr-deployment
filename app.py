"""FastAPI application for Quran audio transcription and storage."""

import os
import firebase_admin
from firebase_admin import credentials
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from huggingface_hub import login

from config import HUGGINGFACE_TOKEN
from routes.audio_prediction import router as audio_prediction_router
from routes.lesson_data import router as lesson_data_router
from routes.qaida_new import router as qaida_new_router
from routes.quran import router as quran_router
from routes.kotlin_quran_similarity import router as kotlin_quran_similarity_router
from routes.delete_data import router as delete_data_router
from routes.health import router as health_router
from utils.app_logger import logger

import torch.multiprocessing as mp
mp.set_start_method("spawn", force=True)


app = FastAPI()

cred = credentials.Certificate(
    "firebase/al-quran-imai-firebase-adminsdk-bh3zo-9309f678af.json"
)
firebase_admin.initialize_app(cred)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize HuggingFace login
login(HUGGINGFACE_TOKEN)

logger.info("Main App startup")

# Get the current working directory
current_directory = os.getcwd()
logger.info("Current Working Directory: %s", current_directory)


# Include routers
app.include_router(audio_prediction_router)
app.include_router(lesson_data_router)
app.include_router(qaida_new_router)
app.include_router(quran_router)
app.include_router(kotlin_quran_similarity_router)
app.include_router(delete_data_router)
app.include_router(health_router)

if __name__ == "__main__":
    # import uvicorn
    # uvicorn.run(app, host="0.0.0.0", port=8001)
    pass
