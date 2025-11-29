import io
import os
import shutil
from fastapi import HTTPException
import librosa
import soundfile as sf
from google.cloud import storage
from google.cloud.exceptions import GoogleCloudError
from utils.app_logger import logger
from config import GCS_CREDENTIALS_PATH

BUCKET_NAME = os.getenv("BUCKET_NAME", "9d-muslim-audio-data-16-01-2025")


async def save_qaida_audio_file_to_gcs(save_dir, unique_name, audio_bytes):
    """Saves audio bytes to a specified directory in a GCS bucket."""
    try:
        # Initialize a client with credentials file
        storage_client = storage.Client.from_service_account_json(
            GCS_CREDENTIALS_PATH, project="d-muslim-app"
        )

        # Get the bucket
        bucket = storage_client.bucket(BUCKET_NAME)

        # Create the full path including the subfolder and unique name
        destination_blob_name = os.path.join(save_dir, unique_name)

        # Create a blob object from the destination path
        blob = bucket.blob(destination_blob_name)

        # Upload the audio bytes to the blob
        blob.upload_from_string(audio_bytes, content_type="audio/wav")

        logger.info("Data saved to GCS successfully -----> Status Code 200")

        return destination_blob_name
    except (GoogleCloudError, OSError, IOError) as e:
        logger.error(
            "Error uploading audio file to GCS: %s -----> Status Code 500 - Fallback to local storage",
            e,
        )
        # Fallback to local storage
        local_path = await save_audio_file_locally(save_dir, unique_name, audio_bytes)
        return local_path


async def save_quran_audio_file_to_gcs(
    save_dir: str, unique_name: str, audio_bytes: bytes
):
    """Saves audio bytes to a specified directory in a GCS bucket."""
    try:
        # Initialize a client with credentials file
        storage_client = storage.Client.from_service_account_json(
            GCS_CREDENTIALS_PATH, project="d-muslim-app"
        )

        # Get the bucket
        bucket = storage_client.bucket(BUCKET_NAME)

        # Create the full path including the subfolder and unique name
        destination_blob_name = os.path.join(save_dir, unique_name)

        # Create a blob object from the destination path
        blob = bucket.blob(destination_blob_name)

        # Upload the audio bytes to the blob
        blob.upload_from_string(audio_bytes, content_type="audio/wav")

        logger.info("Saved audio file to GCS successfully -----> Status Code 200")

        return destination_blob_name
    except (GoogleCloudError, OSError, IOError) as e:
        logger.error(
            "Error uploading audio file to GCS: %s -----> Status Code 500 - Fallback to local storage",
            e,
        )
        # Fallback to local storage
        local_path = await save_audio_file_locally(save_dir, unique_name, audio_bytes)
        return local_path


async def save_audio_file_locally(save_dir, unique_name, audio_bytes):
    """Saves audio bytes to a specified directory locally."""
    try:
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        file_path = os.path.join(save_dir, unique_name)

        with open(file_path, "wb") as f:
            f.write(audio_bytes)

        logger.info("Data Saved Successful -----> Status Code 200")

        return file_path

    except (OSError, IOError) as e:
        logger.error("Error saving audio file locally: %s -----> Status Code 500", e)
        return None


async def move_and_delete_audio_files_from_gcs(
    source_prefix: str, destination_prefix: str
):
    """Moves audio files from a source prefix to a destination prefix
    in GCS and deletes the source prefix."""
    try:
        storage_client = storage.Client(project="d-muslim-app")
        bucket = storage_client.bucket(BUCKET_NAME)

        # List blobs with the source prefix
        blobs = list(bucket.list_blobs(prefix=source_prefix))

        # Move each blob to the destination prefix
        for blob in blobs:
            new_blob_name = blob.name.replace(source_prefix, destination_prefix, 1)
            bucket.copy_blob(blob, bucket, new_blob_name)
            blob.delete()

        # After moving, delete any remaining blobs with the source prefix
        remaining_blobs = list(bucket.list_blobs(prefix=source_prefix))
        for blob in remaining_blobs:
            blob.delete()

        logger.info("Data moved and deleted successfully in GCS -----> Status Code 200")
    except GoogleCloudError as e:
        logger.error(
            "Error moving and deleting audio files in GCS: %s -----> Status Code 500", e
        )
        raise HTTPException(
            status_code=500, detail="Failed to move and delete audio files in GCS"
        ) from e


async def qaida_audio_file(
    save_dir, unique_name, audio_bytes, move=False, original_path=None
):
    try:
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)

        file_path = os.path.join(save_dir, unique_name)

        with open(file_path, "wb") as f:
            f.write(audio_bytes)

        if move and original_path:
            os.rename(original_path, file_path)

        logger.info("Data saved successfully -----> Status Code 200")
        return file_path
    except (OSError, IOError) as e:
        logger.error("Error processing the audio file: %s -----> Status Code 500", e)


async def quran_audio_file(file_path: str, audio_bytes):
    try:
        # Ensure the directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        # Load the audio file with librosa to resample at 32000 Hz
        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=32000)

        # Save the resampled audio using soundfile
        sf.write(file_path, audio, sr)

        logger.info("Data saved successful -----> Status Code 200")
        # Insert lesson data into the database
        # await insert_qaida_data_locally(surah_no, ayah_no, file_path, 0, False, transcript)
    except (OSError, IOError, ValueError) as e:
        logger.error("Error processing the audio file: %s -----> Status Code 500", e)


def move_audio_files(source_folder: str, destination_folder: str):
    try:
        # Ensure the destination directory exists
        if not os.path.exists(destination_folder):
            os.makedirs(destination_folder)

        # Check if the source folder exists
        if os.path.exists(source_folder):
            # Move the folder
            shutil.move(
                source_folder,
                os.path.join(destination_folder, os.path.basename(source_folder)),
            )

        logger.info("Data moved succesful -----> Status Code 200")
    except (OSError, IOError, shutil.Error) as e:
        logger.error("Error moving audio files: %s -----> Status Code 500", e)
