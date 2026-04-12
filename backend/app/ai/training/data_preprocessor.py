"""
Data Preprocessor - Prepare data for model training
"""
import re
import json
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from app.utils.logger import get_logger

logger = get_logger(__name__)

class DataPreprocessor:
    """Preprocess text data for AI model training"""

    def __init__(self):
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 3),
            min_df=2,
            max_df=0.95,
            stop_words='english'
        )

    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text)

        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)

        # Remove special characters (keep letters, numbers, spaces)
        text = re.sub(r'[^a-zA-Z0-9\s]', '', text)

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()

        return text

    def tokenize(self, text: str) -> List[str]:
        """Tokenize text into words"""
        words = text.split()
        return words

    def preprocess_crisis_data(self, data: List[Dict[str, Any]]) -> Tuple[np.ndarray, np.ndarray]:
        """Preprocess data for crisis detection model"""
        texts = []
        labels = []

        for item in data:
            text = self.clean_text(item.get('text', ''))
            if text:
                texts.append(text)
                labels.append(item.get('is_crisis', 0))

        # Vectorize texts
        X = self.tfidf_vectorizer.fit_transform(texts)
        y = np.array(labels)

        logger.info(f"Preprocessed {len(texts)} crisis samples")
        return X, y

    def preprocess_intent_data(self, data: List[Dict[str, Any]]) -> Tuple[List[str], List[str]]:
        """Preprocess data for intent classification"""
        texts = []
        labels = []

        for item in data:
            text = self.clean_text(item.get('text', ''))
            if text:
                texts.append(text)
                labels.append(item.get('intent', 'general'))

        logger.info(f"Preprocessed {len(texts)} intent samples")
        return texts, labels

    def preprocess_sentiment_data(self, data: List[Dict[str, Any]]) -> Tuple[List[str], List[str]]:
        """Preprocess data for sentiment analysis"""
        texts = []
        labels = []

        for item in data:
            text = self.clean_text(item.get('text', ''))
            if text:
                texts.append(text)
                labels.append(item.get('sentiment', 'neutral'))

        logger.info(f"Preprocessed {len(texts)} sentiment samples")
        return texts, labels

    def split_data(self, X, y, test_size: float = 0.2, random_state: int = 42):
        """Split data into train and test sets"""
        return train_test_split(X, y, test_size=test_size, random_state=random_state)

    def create_embeddings(self, texts: List[str], vectorizer=None) -> np.ndarray:
        """Create TF-IDF embeddings"""
        if vectorizer:
            return vectorizer.transform(texts)
        return self.tfidf_vectorizer.transform(texts)

    def load_crisis_dataset(self, filepath: str) -> List[Dict[str, Any]]:
        """Load crisis detection dataset"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return data

    def save_preprocessed_data(self, X, y, filepath: str) -> None:
        """Save preprocessed data"""
        np.savez(filepath, X=X, y=y)
        logger.info(f"Saved preprocessed data to {filepath}")