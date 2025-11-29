"""
Lesson data management API routes.

This module provides FastAPI routes for managing lesson data operations,
including adding lesson data and updating qaida audio records in both
local and remote PostgreSQL databases.

Routes:
    POST /add_lesson_data: Add or update lesson data with authentication
"""
import traceback
from config import internal_token
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
import psycopg2
from utils.extensions import verify_token
from utils.app_logger import logger


router = APIRouter()

class LessonData(BaseModel):
    """
    Pydantic model for lesson data requests.
    
    Attributes:
        lesson_no (str): The lesson number identifier
        alphabet (str): The alphabet character or text being learned
        file_name (str): Name of the audio file associated with the lesson
        internal_user (bool): Flag indicating if request is from internal user (defaults to False)
    """
    lesson_no: str
    alphabet: str
    file_name: str
    internal_user: bool = False

@router.post("/add_lesson_data")
async def add_lesson_data(data: LessonData, 
                        authorization: str = Header(None)):
    """
    Add lesson data endpoint that processes lesson information.
    
    Args:
        data (LessonData): The lesson data containing lesson_no, alphabet, file_name, and internal_user flag
        authorization (str): Authorization header containing the bearer token
    
    Returns:
        dict: Success message if data is processed successfully
        
    Raises:
        HTTPException: 401 if authorization fails, 500 if processing fails
    """
    logger.info('Received lesson data request')
    if not authorization:
        logger.error("Authorization header is missing -----> Status Code 401")
        raise HTTPException(status_code=401, detail='Authorization header is missing')

    try:
        token = authorization.split(" ")[1]
        if token == internal_token:
            # logger.info('Special token detected, bypassing token verification')
            user_info = {'uid': 'bypass_user'}  # Assign a dummy user_info for bypass
        else:
            user_info = verify_token(token) 
            # logger.info(f"User Info {user_info}")
    except Exception as exc:
        logger.error("%s -----> Status Code 401", traceback.format_exc())
        raise HTTPException(status_code=401, detail="Failed to Authorize") from exc

    if user_info is None:
        logger.error("User %s, Invalid Token -----> Status Code 401", user_info)
        raise HTTPException(status_code=401, detail='Invalid token')

    user_id = user_info.get('uid', 'unknown_user')

    try:
        
        file_name = data.file_name
        internal_user = data.internal_user

        # logger.info(f"Lesson No: {lesson_no}, Alphabet: {alphabet}, File Name: {file_name}")

        if internal_user:
            # logger.info("Inserting data locally")
            update_qaida_data_locally(file_name, user_id)
        else:
            # logger.info("Inserting data to remote server")
            insert_qaida_data(file_name, user_id)
        
        logger.info("Data processed successfully -----> Status Code 200")
        return {"message": "Data saved successfully!"}
    except Exception as e:
        logger.error("Error processing lesson data: %s -----> Status Code 500", e)
        raise HTTPException(status_code=500, detail="Failed to process lesson data") from e


def update_qaida_data_locally(file_name, user_id):
    """
    Update qaida audio data in the local database by setting force_fully flag to True.
    
    Args:
        file_name (str): The file name to match against database records
        user_id (str): The user ID to filter the update operation
    
    Raises:
        psycopg2.OperationalError: If database connection fails
        psycopg2.Error: If database operation fails
    """
    # logger.warning(f"File name passed through request 1 {file_name} ::::::::: {user_id}")

    # logger.info("Inserting qaida data locally")
    conn = None

    try:
        conn = psycopg2.connect(
            dbname='qaida_database',
            user='ai_quran',
            password='aiquran123',
            host='localhost'
        )
        cursor = conn.cursor()
        # logger.info("Connected to the database: qaida_database")

        # SQL query to insert data with regex matching on file_name and user_id condition
        update_qaida_query = """
        UPDATE qaida_audio
        SET force_fully = TRUE
        WHERE file_name LIKE %s AND user_id = %s
        """

        file_id = file_name.split('_')[-1]

        file_name_like_pattern = f'%{file_id}%'

        # Execute the query with parameters
        cursor.execute(update_qaida_query, (file_name_like_pattern, user_id))
        conn.commit()
        logger.info("Qaida Data inserted successfully to LOCAL ---> Status Code 200")
    except psycopg2.OperationalError as e:
        logger.error("OperationalError: %s -----> Status Code 500", e)
    except psycopg2.Error as e:
        logger.error("Error: %s -----> Status Code 500", e)
    finally:
        if conn:
            conn.close()

def insert_qaida_data(file_name, user_id):
    """
    Update qaida audio data in the remote database by setting force_fully flag to True.
    
    Args:
        file_name (str): The file name to match against database records
        user_id (str): The user ID to filter the update operation
        
    Raises:
        psycopg2.OperationalError: If database connection fails
        psycopg2.Error: If database operation fails
    """
    # logger.warning(f"File name passed through request{file_name} ::::::::: {user_id}")
    conn = None
    # logger.info("Inserting qaida data to remote server")
    try:
        conn = psycopg2.connect(
            dbname='postgres',
            user='postgres',
            password='aiquran123',
            host='104.198.21.159'
        )
        cursor = conn.cursor()
        # logger.info("Connected to the database: qaida_database")

        # SQL query to insert data with regex matching on file_name and user_id condition
        update_qaida_query = """
        UPDATE qaida_audio
        SET force_fully = TRUE
        WHERE file_name LIKE %s AND user_id = %s
        """

        file_name_like_pattern = f'%{file_name}%'

        # Execute the query with parameters
        cursor.execute(update_qaida_query, (file_name_like_pattern, user_id))
        conn.commit()
        logger.info("Qaida Data inserted successfully to LOCAL ---> Status Code 200")
    except psycopg2.OperationalError as e:
        logger.error("OperationalError: %s -----> Status Code 500", e)
    except psycopg2.Error as e:
        logger.error("Error: %s -----> Status Code 500", e)
    finally:
        if conn:
            conn.close()
