"""
Quran audio transcription API routes.

This module provides FastAPI routes for processing Quran audio files and transcribing
them using AI models. It handles audio file uploads, runs transcriptions, and saves
results to both local and remote databases.

Key features:
- Quran audio transcription using AI models
- Support for both internal and regular users
- Background task processing for file storage (local and GCS)
- Authentication and authorization support

Routes:
    POST /quran: Process Quran audio file and return transcription
"""
import io
import os
import random
import string
import traceback

import librosa
import torch
from fastapi import (
    APIRouter,
    HTTPException,
    File,
    UploadFile,
    Form,
    Header,
    BackgroundTasks,
)
from fastapi.responses import JSONResponse

from config import internal_token
from utils.ai_models import ai_models
from utils.app_logger import logger
from utils.background_tasks import (
    quran_audio_file,
    save_quran_audio_file_to_gcs,
)
from utils.database import (
    insert_quran_data,
    insert_quran_data_locally,
)
from utils.extensions import verify_token

router = APIRouter()


def generate_random_name(length=10):
    """Generate a random lowercase string of specified length."""
    letters = string.ascii_lowercase
    return "".join(random.choice(letters) for _ in range(length))


@router.post("/quran")
async def quran(
    surah_no: str = Form(...),
    ayah_no: str = Form(...),
    internal_user: bool = Form(False),
    audio_file: UploadFile = File(...),
    authorization: str = Header(None),
    background_tasks: BackgroundTasks = BackgroundTasks(),
):
    """Transcribe Quran audio and save to storage."""
    logger.info("Quran API Called")

    if not authorization:
        logger.error("Authorization header is missing -----> Status Code 401")
        raise HTTPException(status_code=401, detail="Authorization header is missing")

    # logger.info(f'Authorization header: {authorization}')

    try:
        token = authorization.split(" ")[1]
        if token == internal_token:
            logger.info("Special token detected, bypassing token verification")
            user_info = {"uid": "bypass_user"}  # Assign a dummy user_info for bypass
        else:
            logger.info("Verifying token = %s", token)
            user_info = verify_token(token)
            # print(f"User Info {user_info}")
    except Exception as _:
        logger.error("%s -----> Status Code 401", traceback.format_exc())
        raise HTTPException(status_code=401, detail="Failed to Authorize") from _

    if user_info is None:
        logger.error("Invalid token -----> Status Code 403")
        raise HTTPException(status_code=403, detail="Invalid token")

    if not surah_no or not ayah_no or not audio_file:
        logger.warning("Missing form data -----> Status Code 400")
        raise HTTPException(status_code=400, detail="Missing form data")

    user_id = user_info.get("uid", "unknown_user")

    try:
        audio_bytes = await audio_file.read()
        audio_array, _ = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        # logger.info(f'Audio sampling rate is {sr}')

        file_size_mb = len(audio_bytes) / (1024 * 1024)
        logger.info("Received file size: %.2f MB", file_size_mb)

        base_dir = "quran_saved_audio"
        user_dir = os.path.join(base_dir, user_id)
        surah_dir = os.path.join(user_dir, f"surah_no_{surah_no}")
        ayah_dir = os.path.join(surah_dir, f"ayah_no_{ayah_no}")

        random_name = generate_random_name()
        unique_name = f"{random_name}.wav"

        file_path = os.path.join(ayah_dir, f"{random_name}.wav")

        try:
            transcript_raw = ai_models["quran"](audio_array)
            transcript = transcript_raw["text"]
        except Exception as e:
            logger.error("Error in transcription: %s", e)
            raise HTTPException(status_code=400, detail="Audio file is not a valid") from e

        # logger.info(f'Transcription successful: {transcript}')
        torch.cuda.empty_cache()

        surah_no = int(surah_no)
        ayah_no = int(ayah_no)

        if internal_user:
            # For bypass user, call quran_audio_file and do not insert data to table
            background_tasks.add_task(quran_audio_file, file_path, audio_bytes)
            background_tasks.add_task(
                insert_quran_data_locally,
                surah_no,
                ayah_no,
                file_path,
                transcript,
                "v2",
                user_id,
            )
        else:
            # For regular users, call save_quran_audio_file_to_gcs and insert data to table
            file_path_or_gcs = await save_quran_audio_file_to_gcs(
                ayah_dir, unique_name, audio_bytes
            )
            if file_path_or_gcs.startswith("/"):
                background_tasks.add_task(
                    insert_quran_data_locally,
                    surah_no,
                    ayah_no,
                    file_path_or_gcs,
                    transcript,
                    "v2",
                    user_id,
                )
            else:
                background_tasks.add_task(
                    insert_quran_data,
                    1122,
                    surah_no,
                    ayah_no,
                    file_path_or_gcs,
                    transcript,
                    "v2",
                    user_id,
                )

        return JSONResponse(
            content={
                "transcript": transcript,
            },
            status_code=200,
        )
    except Exception as _:
        logger.error("%s -----> Status Code 500", traceback.format_exc())
        raise HTTPException(status_code=500, detail="Failed to transcribe audio") from _ 