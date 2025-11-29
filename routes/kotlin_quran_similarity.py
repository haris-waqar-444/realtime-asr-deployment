import io
import traceback
from fastapi import APIRouter, HTTPException, File, UploadFile, Form, Header
from fastapi.responses import JSONResponse
import torch
import librosa
from utils.ai_models import ai_models
from utils.extensions import verify_token
from utils.database import get_verse_by_chapter_and_verse
from utils.kotlin_improved_arabic_comparison import ArabicTextComparator
from utils.app_logger import logger
from config import internal_token

router = APIRouter()

def compare_transcriptions_kotlin(predicted_text, reference_text):
    """Compare predicted transcription words against reference words using improved Kotlin-based logic."""
    logger.info(f"Kotlin Comparison - Predicted: {predicted_text}")
    logger.info(f"Kotlin Comparison - Reference: {reference_text}")

    # Initialize the improved Arabic comparator
    comparator = ArabicTextComparator()

    # Use the target-based comparison from kotlin_improved_arabic_comparison
    results = comparator.compare_texts_target_based(reference_text, predicted_text)

    # Convert results to the expected format for compatibility
    word_comparisons = []
    for result in results:
        # Find the best matching predicted word for this reference word
        predicted_words = predicted_text.strip().split()
        best_predicted_word = ""

        if predicted_words:
            # Find the predicted word with highest similarity to this reference word
            best_similarity = 0
            for pred_word in predicted_words:
                similarity = comparator.calculate_similarity(result.word, pred_word, normalize=True)
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_predicted_word = pred_word

        word_comparisons.append({
            "position": result.index,
            "predicted_word": best_predicted_word if result.similarity > 0.5 else "",
            "reference_word": result.word,
            "similarity_score": int(result.similarity * 100),
            "reference_position": result.index
        })

        if result.similarity > 0.5:
            logger.info(f"'{best_predicted_word}' matched with '{result.word}' -> {int(result.similarity * 100)}%")

    return word_comparisons

@router.post("/quran_similarity_custom")
async def quran_similarity_custom(
    surah_no: str = Form(...),
    ayah_no: str = Form(...),
    audio_file: UploadFile = File(...),
    authorization: str = Header(None)
):
    logger.info("Quran Similarity API Called")

    if not authorization:
        logger.warning('Authorization header is missing')
        raise HTTPException(status_code=401, detail='Authorization header is missing')

    logger.info(f'Authorization header: {authorization}')

    try:
        token = authorization.split(" ")[1]
        if token == internal_token:
            logger.info('Special token detected, bypassing token verification')
            user_info = {'uid': 'bypass_user'}
        else:
            user_info = verify_token(token)
            print(f"User Info {user_info}")
    except Exception as e:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=401, detail="Failed to Authorize")

    if user_info is None:
        logger.warning('Invalid token')
        raise HTTPException(status_code=403, detail='Invalid token')

    if not surah_no or not ayah_no or not audio_file:
        logger.warning('Missing form data')
        raise HTTPException(status_code=400, detail='Missing form data')

    try:
        audio_bytes = await audio_file.read()
        audio_array, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        logger.info(f'Audio sampling rate is {sr}')

        file_size_mb = len(audio_bytes) / (1024 * 1024)
        logger.info(f'Received file size: {file_size_mb:.2f} MB')

        transcript = ai_models["quran"](audio_array)
        logger.info(f'Transcription successful: {transcript}')
        transcription = transcript['text']
        torch.cuda.empty_cache()

        surah_no = int(surah_no)
        ayah_no = int(ayah_no)

        # Get the specific verse from database
        verse = get_verse_by_chapter_and_verse(surah_no, ayah_no)
        if not verse:
            logger.error(f"Verse not found: Chapter {surah_no}, Verse {ayah_no}")
            raise HTTPException(status_code=404, detail=f'Verse not found: Chapter {surah_no}, Verse {ayah_no}')

        reference_text = verse['verse_uthmani']

        type(reference_text)
        logger.info(f"Reference verse (Chapter {surah_no}, Verse {ayah_no}): {reference_text}")

        # Perform word-by-word comparison using improved Kotlin-based logic
        word_comparisons = compare_transcriptions_kotlin(transcription, reference_text)

        # Calculate overall statistics
        total_words = len(word_comparisons)
        if total_words > 0:
            average_similarity = sum(comp['similarity_score'] for comp in word_comparisons) / total_words
            perfect_matches = sum(1 for comp in word_comparisons if comp['similarity_score'] == 100)
        else:
            average_similarity = 0
            perfect_matches = 0

        return JSONResponse(content={
            "surah_no": surah_no,
            "ayah_no": ayah_no,
            "transcript": transcription,
            "reference_text": reference_text,
            "word_comparisons": word_comparisons,
            "statistics": {
                "total_words": total_words,
                "perfect_matches": perfect_matches,
                "average_similarity": round(average_similarity, 2)
            }
        }, status_code=200)
    except Exception as e:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail='Failed to transcribe audio') from e
