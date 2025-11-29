"""
Data deletion API routes.

This module provides FastAPI routes for deleting user audio data. It handles moving
user data to deleted folders and updating database file paths for both local and
cloud storage systems.

Key features:
- Move user audio files to deleted folders
- Support for both internal users (local storage) and regular users (GCS)
- Update database file paths after moving files
- Authentication and authorization support

Routes:
    POST /delete_data: Move user audio data to deleted folders
"""
import traceback

from fastapi import (
    APIRouter,
    HTTPException,
    Form,
    Header,
)
from fastapi.responses import JSONResponse

from config import internal_token
from utils.app_logger import logger
from utils.background_tasks import (
    move_and_delete_audio_files_from_gcs,
    move_audio_files,
)
from utils.database import (
    update_qaida_file_path,
    update_qaida_file_path_locally,
    update_quran_file_path,
    update_quran_file_path_locally,
)
from utils.extensions import verify_token

router = APIRouter()


@router.post("/delete_data")
async def delete_data(
    internal_user: bool = Form(False), authorization: str = Header(None)
):
    """Move user audio data to deleted folders and update file paths."""
    logger.info("Request Received for Delete Data")

    if not authorization:
        logger.warning("Authorization header is missing -----> Status Code 401")
        raise HTTPException(status_code=401, detail="Authorization header is missing")

    logger.info("Authorization header: %s", authorization)

    try:
        token = authorization.split(" ")[1]
        if token == internal_token:
            logger.info("Special token detected, bypassing token verification")
            user_info = {"uid": "bypass_user"}  # Assign a dummy user_info for bypass
        else:
            user_info = verify_token(token)
            print(f"User Info {user_info}")
    except Exception as _:
        logger.error("%s -----> Status Code 401", traceback.format_exc())
        raise HTTPException(status_code=401, detail="Failed to Authorize") from _

    if user_info is None:
        logger.error("Invalid token -----> Status Code 403")
        raise HTTPException(status_code=403, detail="Invalid token")

    user_id = user_info.get("uid", "unknown_user")
    if user_id:
        qaida_source_prefix = f"qaida_saved_audio/{user_id}/"
        qaida_destination_prefix = f"deleted_qaida/{user_id}/"
        quran_source_prefix = f"quran_saved_audio/{user_id}/"
        quran_destination_prefix = f"deleted_quran/{user_id}/"

        if internal_user:
            # For bypass user, move files locally
            move_audio_files(qaida_source_prefix, qaida_destination_prefix)
            move_audio_files(quran_source_prefix, quran_destination_prefix)

            # Update file paths locally
            await update_qaida_file_path_locally(
                user_id, qaida_source_prefix, qaida_destination_prefix
            )
            await update_quran_file_path_locally(
                user_id, quran_source_prefix, quran_destination_prefix
            )

            # logger.info("Data Was Moved and Source Folders Deleted Successfully for Local")
            return JSONResponse(
                content={
                    "status": "Data Deletion Scheduled for Local User",
                    "status_code": 200,
                }
            )

        else:
            # For regular users, move files in GCS
            move_and_delete_audio_files_from_gcs(
                qaida_source_prefix, qaida_destination_prefix
            )
            move_and_delete_audio_files_from_gcs(
                quran_source_prefix, quran_destination_prefix
            )

            # Update file paths in GCP
            await update_qaida_file_path(
                user_id, qaida_source_prefix, qaida_destination_prefix
            )
            await update_quran_file_path(
                user_id, quran_source_prefix, quran_destination_prefix
            )

            logger.info(
                "Data Was Moved and Source Folders Deleted Successfully for GCP"
            )
            return JSONResponse(
                content={
                    "status": "Data Deletion Scheduled for GCP",
                    "status_code": 200,
                }
            )

    else:
        logger.error("User ID not provided -----> Status Code 400")
        return JSONResponse(
            content={"status": "User ID not provided", "status_code": 400}
        ) 