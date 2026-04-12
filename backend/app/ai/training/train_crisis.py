"""
Crisis Detection Model Training
"""
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from app.ai.training.data_preprocessor import DataPreprocessor
from app.utils.logger import get_logger

logger = get_logger(__name__)

class CrisisTrainer:
    """Trainer for crisis detection model"""

    def __init__(self):
        self.preprocessor = DataPreprocessor()
        self.model = RandomForestClassifier(
            n_estimators=200,
            max_depth=20,
            min_samples_split=5,
            random_state=42,
            n_jobs=-1
        )
        self.vectorizer = None

    def train(self, data_path: str, model_save_path: str) -> dict:
        """Train the crisis detection model"""
        try:
            # Load and preprocess data
            data = self.preprocessor.load_crisis_dataset(data_path)
            X, y = self.preprocessor.preprocess_crisis_data(data)

            # Save vectorizer
            self.vectorizer = self.preprocessor.tfidf_vectorizer

            # Split data
            X_train, X_test, y_train, y_test = self.preprocessor.split_data(X, y)

            # Train model
            logger.info(f"Training crisis detection model on {X_train.shape[0]} samples")
            self.model.fit(X_train, y_train)

            # Evaluate
            y_pred = self.model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            report = classification_report(y_test, y_pred)

            logger.info(f"Model accuracy: {accuracy:.4f}")
            logger.info(f"Classification Report:\n{report}")

            # Save model and vectorizer
            joblib.dump(self.model, f"{model_save_path}/model.pkl")
            joblib.dump(self.vectorizer, f"{model_save_path}/vectorizer.pkl")

            return {
                'success': True,
                'accuracy': accuracy,
                'report': report,
                'train_samples': X_train.shape[0],
                'test_samples': X_test.shape[0]
            }

        except Exception as e:
            logger.error(f"Training failed: {str(e)}")
            return {'success': False, 'error': str(e)}

    def evaluate(self, model_path: str, test_data_path: str) -> dict:
        """Evaluate trained model"""
        try:
            # Load model
            model = joblib.load(f"{model_path}/model.pkl")
            vectorizer = joblib.load(f"{model_path}/vectorizer.pkl")

            # Load test data
            data = self.preprocessor.load_crisis_dataset(test_data_path)
            texts = [self.preprocessor.clean_text(item.get('text', '')) for item in data]
            y_true = [item.get('is_crisis', 0) for item in data]

            # Transform texts
            X_test = vectorizer.transform(texts)

            # Predict
            y_pred = model.predict(X_test)

            # Metrics
            accuracy = accuracy_score(y_true, y_pred)
            report = classification_report(y_true, y_pred)

            return {
                'success': True,
                'accuracy': accuracy,
                'report': report,
                'confusion_matrix': confusion_matrix(y_true, y_pred).tolist()
            }

        except Exception as e:
            logger.error(f"Evaluation failed: {str(e)}")
            return {'success': False, 'error': str(e)}