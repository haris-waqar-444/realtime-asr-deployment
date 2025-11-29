"""
Audio prediction API routes for Qaida learning.

This module provides FastAPI routes for processing audio files and making predictions
using AI models. It handles audio file uploads, runs predictions through various
machine learning models, and saves results to both local and remote databases.

Key features:
- Audio file processing and normalization (16kHz mono)
- AI model predictions for Qaida (Quranic learning) content
- Background task processing for file storage (local and GCS)
- Database operations for storing prediction results
- Authentication and authorization support

Routes:
    POST /qaida/{model_type}: Process audio file and return predictions
"""
import os
import traceback
from fastapi import (
    APIRouter,
    HTTPException,
    File,
    UploadFile,
    Form,
    Header,
    BackgroundTasks,
)
from pydantic import BaseModel
from config import internal_token
import librosa
import io

# from utils.lessons import lessons
from utils.ai_models import ai_models
from utils.extensions import verify_token
from utils.model_utils import formatPrediction
from utils.background_tasks import qaida_audio_file, save_qaida_audio_file_to_gcs
from utils.database import insert_qaida_data, insert_qaida_data_locally
from utils.app_logger import logger


router = APIRouter()

logger.info("Audio Prediction App startup")


class AudioData(BaseModel):
    label: str = None


@router.post("/qaida/{model_type}")
async def predict_lesson_audio_old(
    model_type: str,
    audio_file: UploadFile = File(...),
    label: str = Form(None),
    new_name: str = Form(None),
    internal_user: bool = Form(False),
    authorization: str = Header(None),
    background_tasks: BackgroundTasks = BackgroundTasks(),
):
    logger.info("Received prediction request")

    if not authorization:
        logger.error("%s Status Code -----> 401", authorization)
        raise HTTPException(status_code=401, detail="No Authorization header provided")

    try:
        token = authorization.split(" ")[1]
        if token == internal_token:
            logger.info("Special token detected, bypassing token verification")
            user_info = {"uid": "bypass_user"}  # Assign a dummy user_info for bypass
        else:
            user_info = verify_token(token)
            # print(f"User Info {user_info}")
    except Exception as e:
        logger.error("%s Status Code -----> 401", traceback.format_exc())
        raise HTTPException(status_code=401, detail="Failed to Authorize") from e

    if user_info is None:
        logger.error("Invalid token: User %s -----> Status Code 401", user_info)
        raise HTTPException(status_code=401, detail="Invalid token")
    version = "v1"
    audio_data = AudioData(label=label)
    audio_bytes = await audio_file.read()
    audio, _ = librosa.load(io.BytesIO(audio_bytes), sr=16000)
    audio = librosa.to_mono(audio)

    user_id = user_info.get("uid", "unknown_user")

    if model_type in ai_models:

        model = ai_models[model_type]
        if model is None:
            logger.error("Model not found -----> Status Code 400")
            raise HTTPException(status_code=400, detail="Model not found")

        predictions = model(audio)
        logger.warning("Predictions: %s", predictions)
        formatted_predictions = formatPrediction(predictions)

        base_dir = f"qaida_saved_audio/{user_id}/{model_type}"
        save_dir = f"{base_dir}/{audio_data.label}" if audio_data.label else base_dir
        unique_name = f"{new_name}.wav"

        probability = 0.0
        for pred in formatted_predictions:
            if pred["label"] == audio_data.label:
                probability = pred["probability"]
                break
        #     else: # no direct match found, try to find in lessons dict
        #         lesson_dict = lessons.get(model_type, {}) # Safely get lesson dict, default to empty dict if not found
        #         for _, alphabet_variation in lesson_dict.items():
        #             if alphabet_variation == audio_data.label:
        #                 probability = pred['probability']
        #                 break

        # logger.info(f"Probability >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>: {probability}")

        file_path = os.path.join(save_dir, unique_name)

        force_fully = False

        if model_type == "lesson1":
            version = "v2"

        if internal_user:
            # For bypass user, call qaida_audio_file and do not insert data to table
            background_tasks.add_task(
                qaida_audio_file, save_dir, unique_name, audio_bytes
            )
            background_tasks.add_task(
                insert_qaida_data_locally,
                model_type,
                audio_data.label,
                file_path,
                probability,
                force_fully,
                version,
                user_id,
            )
        else:
            file_path_or_gcs = await save_qaida_audio_file_to_gcs(
                save_dir, unique_name, audio_bytes
            )
            if file_path_or_gcs.startswith("/"):
                # logger.info(f"force_fully: {force_fully}")
                background_tasks.add_task(
                    insert_qaida_data_locally,
                    model_type,
                    audio_data.label,
                    file_path_or_gcs,
                    probability,
                    force_fully,
                    version,
                    user_id,
                )
            else:
                # logger.info(f"force_fully: {force_fully}")
                background_tasks.add_task(
                    insert_qaida_data,
                    model_type,
                    audio_data.label,
                    file_path_or_gcs,
                    probability,
                    force_fully,
                    version,
                    user_id,
                )

        logger.info("Response Successful -----> Status Code 200")
        logger.info("Formatted Predictions: %s", formatted_predictions)
        return formatted_predictions
    else:
        logger.error("Invalid model type: %s -----> Status Code 400", model_type)
        raise HTTPException(status_code=400, detail="Invalid model type")
