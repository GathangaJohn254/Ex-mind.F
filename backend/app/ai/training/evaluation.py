"""
Model Evaluation Utilities
"""
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
from app.utils.logger import get_logger

logger = get_logger(__name__)

class ModelEvaluator:
    """Evaluate AI models"""

    def __init__(self):
        pass

    def evaluate_classification(self, y_true, y_pred, labels=None) -> dict:
        """Evaluate classification model"""
        metrics = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, average='weighted', zero_division=0),
            'recall': recall_score(y_true, y_pred, average='weighted', zero_division=0),
            'f1': f1_score(y_true, y_pred, average='weighted', zero_division=0),
            'report': classification_report(y_true, y_pred, output_dict=True),
            'confusion_matrix': confusion_matrix(y_true, y_pred).tolist()
        }

        logger.info(f"Evaluation results - Accuracy: {metrics['accuracy']:.4f}")
        return metrics

    def plot_confusion_matrix(self, y_true, y_pred, labels=None, save_path=None):
        """Plot confusion matrix"""
        cm = confusion_matrix(y_true, y_pred)

        plt.figure(figsize=(10, 8))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                    xticklabels=labels, yticklabels=labels)
        plt.title('Confusion Matrix')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')

        if save_path:
            plt.savefig(save_path)
            logger.info(f"Confusion matrix saved to {save_path}")

        plt.close()

    def compare_models(self, models_results: dict) -> dict:
        """Compare multiple models"""
        comparison = {}

        for model_name, results in models_results.items():
            comparison[model_name] = {
                'accuracy': results.get('accuracy', 0),
                'precision': results.get('precision', 0),
                'recall': results.get('recall', 0),
                'f1': results.get('f1', 0)
            }

        # Find best model
        best_model = max(comparison.items(), key=lambda x: x[1]['accuracy'])

        return {
            'comparison': comparison,
            'best_model': best_model[0],
            'best_accuracy': best_model[1]['accuracy']
        }

    def evaluate_crisis_model(self, model, test_data, threshold=0.5) -> dict:
        """Evaluate crisis detection model with custom threshold"""
        probabilities = model.predict_proba(test_data)[:, 1]

        # Test different thresholds
        thresholds = [0.3, 0.5, 0.7, 0.85]
        results = {}

        for thresh in thresholds:
            predictions = (probabilities >= thresh).astype(int)
            results[str(thresh)] = {
                'accuracy': accuracy_score(y_true, predictions),
                'precision': precision_score(y_true, predictions, zero_division=0),
                'recall': recall_score(y_true, predictions, zero_division=0),
                'f1': f1_score(y_true, predictions, zero_division=0)
            }

        return results