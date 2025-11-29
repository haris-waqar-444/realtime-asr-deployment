import torch
import os
from transformers import pipeline
from huggingface_hub import login

device = "cuda" if torch.cuda.is_available() else "cpu"

# Get token from environment variable
token = os.getenv("HUGGINGFACE_HUB_TOKEN")
if token:
    login(token=token)

ai_models = {
    "lesson1": pipeline("audio-classification", model="9DTechnologies/qaida-lesson1-classification-test", device=device),
    "lesson2": pipeline("audio-classification", model="9DTechnologies/lesson2_v1", device=device),
    "lesson3": pipeline("audio-classification", model="9DTechnologies/qaida-lesson3-classification", device=device),
    "lesson4": pipeline("audio-classification", model="9DTechnologies/qaida-lesson4-classification", device=device),
    "lesson5": pipeline("audio-classification", model="9DTechnologies/qaida-lesson5-classification", device=device),
    "lesson6": pipeline("audio-classification", model="9DTechnologies/qaida-Lesson6-classification", device=device),
    "lesson7": pipeline("audio-classification", model="9DTechnologies/qaida-Lesson7-classification", device=device),
    "lesson8_9": pipeline("audio-classification", model="9DTechnologies/New-Lesson8-9results", device=device),
    "lesson10": pipeline("audio-classification", model="9DTechnologies/qaida-lesson10-classification", device=device),
    "lesson16": pipeline("audio-classification", model="9DTechnologies/lesson11_v1", device=device),
    "quran": pipeline("automatic-speech-recognition", model="9DTechnologies/Quran-ASR-Full-v2", device=device)
}
