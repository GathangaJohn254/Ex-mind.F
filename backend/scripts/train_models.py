"""
Train Models Script - Train AI models
"""
import sys
import os
import argparse

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ai.training.train_crisis import CrisisTrainer
from app.ai.training.train_intent import IntentTrainer
from app.ai.training.train_sentiment import SentimentTrainer
from app.ai.training.data_preprocessor import DataPreprocessor
from app.utils.logger import get_logger

logger = get_logger(__name__)

def train_crisis_model(data_path, model_save_path):
    """Train crisis detection model"""
    print("\n" + "="*60)
    print("Training Crisis Detection Model")
    print("="*60)
    
    trainer = CrisisTrainer()
    result = trainer.train(data_path, model_save_path)
    
    if result['success']:
        print(f"\n✓ Model trained successfully!")
        print(f"  Accuracy: {result['accuracy']:.4f}")
        print(f"  Train samples: {result['train_samples']}")
        print(f"  Test samples: {result['test_samples']}")
    else:
        print(f"\n✗ Training failed: {result.get('error')}")
    
    return result

def train_intent_model(data_path, model_save_path, epochs=5):
    """Train intent classification model"""
    print("\n" + "="*60)
    print("Training Intent Classification Model")
    print("="*60)
    
    trainer = IntentTrainer()
    result = trainer.train(data_path, model_save_path, epochs)
    
    if result['success']:
        print(f"\n✓ Model trained successfully!")
        print(f"  Number of classes: {result['num_classes']}")
        print(f"  Classes: {', '.join(result['classes'])}")
        print(f"  Final accuracy: {result['final_accuracy']:.4f}")
    else:
        print(f"\n✗ Training failed: {result.get('error')}")
    
    return result

def train_sentiment_model(data_path, model_save_path, epochs=5):
    """Train sentiment analysis model"""
    print("\n" + "="*60)
    print("Training Sentiment Analysis Model")
    print("="*60)
    
    trainer = SentimentTrainer()
    result = trainer.train(data_path, model_save_path, epochs)
    
    if result['success']:
        print(f"\n✓ Model trained successfully!")
        print(f"  Number of classes: {result['num_classes']}")
        print(f"  Classes: {', '.join(result['classes'])}")
        print(f"  Final accuracy: {result['final_accuracy']:.4f}")
    else:
        print(f"\n✗ Training failed: {result.get('error')}")
    
    return result

def preprocess_data(input_path, output_path):
    """Preprocess training data"""
    print("\n" + "="*60)
    print("Preprocessing Training Data")
    print("="*60)
    
    preprocessor = DataPreprocessor()
    
    try:
        data = preprocessor.load_crisis_dataset(input_path)
        X, y = preprocessor.preprocess_crisis_data(data)
        preprocessor.save_preprocessed_data(X, y, output_path)
        print(f"\n✓ Data preprocessed successfully!")
        print(f"  Samples: {X.shape[0]}")
        print(f"  Features: {X.shape[1] if hasattr(X, 'shape') else 'N/A'}")
        return {'success': True}
    except Exception as e:
        print(f"\n✗ Preprocessing failed: {str(e)}")
        return {'success': False, 'error': str(e)}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train AI models')
    parser.add_argument('--model', choices=['crisis', 'intent', 'sentiment', 'all'], default='all')
    parser.add_argument('--data', help='Path to training data')
    parser.add_argument('--output', help='Path to save model')
    parser.add_argument('--epochs', type=int, default=5, help='Number of epochs (for transformer models)')
    parser.add_argument('--preprocess', action='store_true', help='Preprocess data only')
    
    args = parser.parse_args()
    
    # Set default paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data', 'training')
    model_dir = os.path.join(base_dir, 'app', 'ai', 'models')
    
    if args.preprocess:
        input_path = args.data or os.path.join(data_dir, 'crisis_data.json')
        output_path = args.output or os.path.join(data_dir, 'preprocessed.npz')
        preprocess_data(input_path, output_path)
    
    else:
        if args.model in ['crisis', 'all']:
            data_path = args.data or os.path.join(data_dir, 'crisis_data.json')
            model_path = args.output or os.path.join(model_dir, 'crisis_model')
            train_crisis_model(data_path, model_path)
        
        if args.model in ['intent', 'all']:
            data_path = args.data or os.path.join(data_dir, 'intent_data.json')
            model_path = args.output or os.path.join(model_dir, 'intent_model')
            train_intent_model(data_path, model_path, args.epochs)
        
        if args.model in ['sentiment', 'all']:
            data_path = args.data or os.path.join(data_dir, 'sentiment_data.json')
            model_path = args.output or os.path.join(model_dir, 'sentiment_model')
            train_sentiment_model(data_path, model_path, args.epochs)