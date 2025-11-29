#!/usr/bin/env python3
"""Kotlin-based Arabic text comparison for ASR integration."""

import re
from typing import List, NamedTuple, Tuple, Dict, Any


class WordComparisonResult(NamedTuple):
    """Result of word comparison."""
    index: int
    word: str
    similarity: float


class ArabicTextComparator:
    """Kotlin-based Arabic text comparator with Levenshtein distance."""

    def __init__(self):
        self.zero_width_chars = ['\u200B', '\u200C', '\u200D', '\uFEFF', '\u061C']
        self.arabic_diacritics = [
            '\u064B', '\u064C', '\u064D', '\u064E', '\u064F', '\u0650', '\u0651',
            '\u0652', '\u0653', '\u0654', '\u0655', '\u0656', '\u0657', '\u0658',
            '\u0659', '\u065A', '\u065B', '\u065C', '\u065D', '\u065E', '\u065F', '\u0670'
        ]
    
    def calculate_levenshtein(self, a: str, b: str) -> int:
        """Calculate Levenshtein distance between two strings."""
        dp = [[0 for _ in range(len(b) + 1)] for _ in range(len(a) + 1)]

        for i in range(len(a) + 1):
            dp[i][0] = i
        for j in range(len(b) + 1):
            dp[0][j] = j

        for i in range(1, len(a) + 1):
            for j in range(1, len(b) + 1):
                if a[i - 1] == b[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1]
                else:
                    dp[i][j] = min(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1]) + 1

        return dp[len(a)][len(b)]
    
    def get_similarity_percentage(self, word1: str, word2: str) -> float:
        """Calculate similarity percentage using Levenshtein distance."""
        distance = self.calculate_levenshtein(word1, word2)
        max_length = max(len(word1), len(word2))
        return 100.0 if max_length == 0 else (1 - (distance / max_length)) * 100
    
    def standardize_arabic(self, input_text: str) -> str:
        """Standardize Arabic text by removing diacritics and normalizing characters."""
        text = input_text

        text = re.sub(r'[ًٌٍَُِّْٰٓۙ‏ـٰﷺﭻء]', '', text)
        text = re.sub(r'[ًٌٍَُِّْٰٓۙ\u200Fـٰﷺﭻﺍء]', '', text)
        text = re.sub(r'[\u200Cۚ]', '', text)

        text = re.sub(r'ٱ', 'ا', text)
        text = re.sub(r'ى', 'ي', text)
        text = re.sub(r'ﺍ', 'ا', text)
        text = re.sub(r'ۡ', '', text)

        replacements = [
            ("ٱ", "ا"), (",\u200C,ۚ,", ""), ("ى", "ي"), ("ﺍ", "ا"), ("ۡ", ""),
            (" ۡ", ""), ("ۡ ", ""), ("ۗ", ""), (" ۗ", ""), ("ۗ ", ""), ("ۖ", ""),
            ("ۘ", ""), (" ۘ", ""), (" ۘ ", ""), ("ۙ", ""), ("ۙ ", ""), ("ۚ", ""),
            ("ۚ ", ""), ("ۛ", ""), ("ۛ ", ""), (" ۛ", ""), ("ۖ,", ""), (" ۖ", ""),
            ("ۖ ", ""), ("؞", ""), ("ًا ۚ", "ا"), (" ۜ", ""), ("ۜ  ", ""), ("ۜ", "")
        ]

        for old, new in replacements:
            text = text.replace(old, new)

        text = re.sub(r'[‏ـﷺﭻﺍ]', '', text)
        return text
    
    def compare_texts_target_based(self, keyword_raw: str, source_raw: str) -> List[WordComparisonResult]:
        """Compare texts and return similarity results for each target word."""
        keyword_words = keyword_raw.split(" ")
        source_words = source_raw.split(" ")

        keyword_normalized = [self.standardize_arabic(word) for word in keyword_words]
        source_normalized = [self.standardize_arabic(word) for word in source_words]

        results = []
        for index, target_word in enumerate(keyword_words):
            normalized_target = keyword_normalized[index]

            best_similarity = 0.0
            if source_normalized:
                similarities = [
                    self.get_similarity_percentage(normalized_target, source_norm) / 100.0
                    for source_norm in source_normalized
                ]
                best_similarity = max(similarities) if similarities else 0.0

            results.append(WordComparisonResult(index, target_word, best_similarity))

        return results
    
    def normalize_arabic_text(self, text: str, remove_diacritics: bool = False) -> str:
        """Normalize Arabic text for comparison (API compatibility)."""
        return self.standardize_arabic(text)

    def calculate_similarity(self, text1: str, text2: str,
                           normalize: bool = True,
                           remove_diacritics: bool = False) -> float:
        """Calculate similarity between two Arabic texts using Levenshtein distance."""
        if normalize:
            text1 = self.standardize_arabic(text1)
            text2 = self.standardize_arabic(text2)

        if not text1 and not text2:
            return 1.0
        if not text1 or not text2:
            return 0.0

        percentage = self.get_similarity_percentage(text1, text2)
        return percentage / 100.0
    
    def compare_word_lists(self, predicted_words: List[str], reference_words: List[str]) -> List[Tuple[int, int]]:
        """Compare two lists of words and return similarity scores."""
        similarities = []
        max_length = max(len(predicted_words), len(reference_words))

        for i in range(max_length):
            pred_word = predicted_words[i] if i < len(predicted_words) else ""
            ref_word = reference_words[i] if i < len(reference_words) else ""

            if not pred_word and not ref_word:
                continue
            elif not pred_word or not ref_word:
                similarity = 0.0
            else:
                similarity_ratio = self.calculate_similarity(pred_word, ref_word, normalize=True)
                similarity = similarity_ratio

            similarities.append((i, int(similarity * 100)))

        return similarities

    def analyze_differences(self, text1: str, text2: str) -> Dict[str, Any]:
        """Analyze detailed differences between two Arabic texts."""
        norm1 = self.standardize_arabic(text1)
        norm2 = self.standardize_arabic(text2)

        return {
            'exact_match': text1 == text2,
            'normalized_match': norm1 == norm2,
            'levenshtein_distance': self.calculate_levenshtein(norm1, norm2),
            'similarity_percentage': self.get_similarity_percentage(norm1, norm2),
            'length_difference': abs(len(text1) - len(text2)),
        }
