"""Database utility functions for PostgreSQL operations with Qaida and Quran data."""

import time
from datetime import datetime

import psycopg2

from utils.app_logger import logger


async def insert_qaida_data(
    lesson_no, alphabet, file_name, probability, force_fully, version, user_id
):
    """Insert Qaida audio data to Google Cloud PostgreSQL database."""
    conn = None
    timestamp = datetime.now()
    try:
        conn = psycopg2.connect(
            dbname="postgres",
            user="postgres",
            password="aiquran123",
            host="104.198.21.159",
        )
        cursor = conn.cursor()
        insert_qaida_query = """
        INSERT INTO qaida_audio (lesson_no, alphabet, file_name, probability, force_fully, timestamp, version, user_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(
            insert_qaida_query,
            (
                lesson_no,
                alphabet,
                file_name,
                probability,
                force_fully,
                timestamp,
                version,
                user_id,
            ),
        )
        conn.commit()
        logger.info("Qaida Data inserted successfully to GOOGLE ----> Status Code 200")
    except psycopg2.OperationalError as e:
        logger.error("OperationalError: %s -----> Status Code 404", e)
    except psycopg2.Error as e:
        logger.error("Error: %s -----> Status Code 404", e)
    finally:
        if conn:
            conn.close()


async def insert_quran_data(
    audio_id, chapter_id, verse_no, file_name, transcript: str, version, user_id
):
    """Insert Quran audio data to Google Cloud PostgreSQL database."""
    conn = None
    timestamp = datetime.now()
    try:
        conn = psycopg2.connect(
            dbname="postgres",
            user="postgres",
            password="aiquran123",
            host="104.198.21.159",
        )
        cursor = conn.cursor()
        insert_quran_query = """
        INSERT INTO quran_audio (audio_id, chapter_id, verse_no, file_name, timestamp, transcript, version, user_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(
            insert_quran_query,
            (
                audio_id,
                chapter_id,
                verse_no,
                file_name,
                timestamp,
                transcript,
                version,
                user_id,
            ),
        )
        conn.commit()
        logger.info("Data inserted successfully to GOOGLE ----> Status Code 200")
    except psycopg2.OperationalError as e:
        logger.error("OperationalError: %s -----> Status Code 404", e)
    except psycopg2.Error as e:
        logger.error("Error: %s -----> Status Code 404", e)
    finally:
        if conn:
            conn.close()


async def insert_qaida_data_locally(
    lesson_no, alphabet, file_name, probability, force_fully, version, user_id
):
    """Insert Qaida audio data to local PostgreSQL database."""
    conn = None
    timestamp = datetime.now()
    try:
        conn = psycopg2.connect(
            dbname="qaida_database",
            user="ai_quran",
            password="aiquran123",
            host="localhost",
        )
        cursor = conn.cursor()
        # logger.info("Connected to the database: qaida_database")
        insert_qaida_query = """
        INSERT INTO qaida_audio (lesson_no, alphabet, file_name, probability, force_fully, timestamp, version, user_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(
            insert_qaida_query,
            (
                lesson_no,
                alphabet,
                file_name,
                probability,
                force_fully,
                timestamp,
                version,
                user_id,
            ),
        )
        conn.commit()
        logger.info("Qaida Data inserted successfully to LOCAL ----> Status Code 200")
    except psycopg2.OperationalError as e:
        logger.error("OperationalError: %s -----> Status Code 404", e)
    except psycopg2.Error as e:
        logger.error("Error: %s -----> Status Code 404", e)
    finally:
        if conn:
            conn.close()


async def insert_quran_data_locally(
    chapter_id, verse_no, file_name, transcript: str, version, user_id
):
    """Insert Quran audio data to local PostgreSQL database."""
    conn = None
    timestamp = datetime.now()
    try:
        conn = psycopg2.connect(
            dbname="quran_database",
            user="ai_quran",
            password="aiquran123",
            host="localhost",
        )
        cursor = conn.cursor()
        insert_quran_query = """
        INSERT INTO quran_audio (chapter_id, verse_no, file_name, timestamp, transcript, version, user_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(
            insert_quran_query,
            (chapter_id, verse_no, file_name, timestamp, transcript, version, user_id),
        )
        conn.commit()
        logger.info("Data inserted successfully to LOCAL ----> Status Code 200")
    except psycopg2.OperationalError as e:
        logger.error("OperationalError: %s -----> Status Code 404", e)
    except psycopg2.Error as e:
        logger.error("Error: %s -----> Status Code 404", e)
    finally:
        if conn:
            conn.close()


def current_milli_time():
    """Return current time in milliseconds."""
    return round(time.time() * 1000)


async def update_qaida_file_path(user_id, old_prefix, new_prefix):
    """Update Qaida file paths in Google Cloud PostgreSQL database."""
    conn = None
    try:
        conn = psycopg2.connect(
            dbname="postgres",
            user="postgres",
            password="aiquran123",
            host="104.198.21.159",
        )
        cursor = conn.cursor()
        update_query = """
        UPDATE qaida_audio
        SET file_name = REPLACE(file_name, %s, %s)
        WHERE user_id = %s
        """
        cursor.execute(update_query, (old_prefix, new_prefix, user_id))
        conn.commit()
        logger.info(
            "Qaida file paths updated successfully in GCP -----> Status Code 200"
        )
    except psycopg2.OperationalError as e:
        logger.error("OperationalError: %s -----> Status Code 404", e)
    except psycopg2.Error as e:
        logger.error("Error: %s -----> Status Code 404", e)
    finally:
        if conn:
            conn.close()


async def update_quran_file_path(user_id, old_prefix, new_prefix):
    """Update Quran file paths in Google Cloud PostgreSQL database."""
    conn = None
    try:
        conn = psycopg2.connect(
            dbname="postgres",
            user="postgres",
            password="aiquran123",
            host="104.198.21.159",
        )
        cursor = conn.cursor()
        update_query = """
        UPDATE quran_audio
        SET file_name = REPLACE(file_name, %s, %s)
        WHERE user_id = %s
        """
        cursor.execute(update_query, (old_prefix, new_prefix, user_id))
        conn.commit()
        logger.info(
            "Quran file paths updated successfully in GCP -----> Status Code 200"
        )
    except psycopg2.OperationalError as e:
        logger.error("OperationalError: %s -----> Status Code 404", e)
    except psycopg2.Error as e:
        logger.error("Error: %s -----> Status Code 404", e)
    finally:
        if conn:
            conn.close()


async def update_qaida_file_path_locally(user_id, old_prefix, new_prefix):
    """Update Qaida file paths in local PostgreSQL database."""
    conn = None
    try:
        conn = psycopg2.connect(
            dbname="qaida_database",
            user="ai_quran",
            password="aiquran123",
            host="localhost",
        )
        cursor = conn.cursor()
        update_query = """
        UPDATE qaida_audio
        SET file_name = REPLACE(file_name, %s, %s)
        WHERE user_id = %s
        """
        cursor.execute(update_query, (old_prefix, new_prefix, user_id))
        conn.commit()
        logger.info(
            "Qaida file paths updated successfully locally -----> Status Code 200"
        )
    except psycopg2.OperationalError as e:
        logger.error("OperationalError: %s -----> Status Code 404", e)
    except psycopg2.Error as e:
        logger.error("Error: %s -----> Status Code 404", e)
    finally:
        if conn:
            conn.close()


async def update_quran_file_path_locally(user_id, old_prefix, new_prefix):
    """Update Quran file paths in local PostgreSQL database."""
    conn = None
    try:
        conn = psycopg2.connect(
            dbname="quran_database",
            user="ai_quran",
            password="aiquran123",
            host="localhost",
        )
        cursor = conn.cursor()
        update_query = """
        UPDATE quran_audio
        SET file_name = REPLACE(file_name, %s, %s)
        WHERE user_id = %s
        """
        cursor.execute(update_query, (old_prefix, new_prefix, user_id))
        conn.commit()
        logger.info(
            "Quran file paths updated successfully locally -----> Status Code 200"
        )
    except psycopg2.OperationalError as e:
        logger.error("OperationalError: %s -----> Status Code 404", e)
    except psycopg2.Error as e:
        logger.error("Error: %s -----> Status Code 404", e)
    finally:
        if conn:
            conn.close()

def get_verse_by_chapter_and_verse(chapter_id, verse_no):
    """
    Retrieve a specific verse by chapter_id and verse_no from the quran_verses table.

    Args:
        chapter_id (int): Chapter ID
        verse_no (int): Verse number

    Returns:
        dict or None: Verse data as dictionary or None if not found
    """
    try:
        conn = psycopg2.connect(
            dbname="postgres",
            user="postgres",
            password="aiquran123",
            host="104.198.21.159",
        )
        cursor = conn.cursor()

        query = """
        SELECT id, chapter_id, verse_no, verse_uthmani, created_at
        FROM quran_verse_align
        WHERE chapter_id = %s AND verse_no = %s
        """

        cursor.execute(query, (chapter_id, verse_no))
        result = cursor.fetchone()

        if result:
            return {
                'id': result[0],
                'chapter_id': result[1],
                'verse_no': result[2],
                'verse_uthmani': result[3],
                'created_at': result[4]
            }
        return None

    except psycopg2.Error as e:
        logger.error("Error retrieving verse : %s", e)
        return None
    finally:
        if conn:
            conn.close()