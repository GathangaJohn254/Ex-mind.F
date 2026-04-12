"""
Intent Classification Model Training
"""
import torch
import torch.nn as nn
from transformers import BertTokenizer, BertForSequenceClassification, AdamW
from torch.utils.data import DataLoader, TensorDataset
from sklearn.preprocessing import LabelEncoder
import numpy as np
from app.ai.training.data_preprocessor import DataPreprocessor
from app.utils.logger import get_logger

logger = get_logger(__name__)

class IntentTrainer:
    """Trainer for intent classification model"""

    def __init__(self):
        self.preprocessor = DataPreprocessor()
        self.tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
        self.label_encoder = LabelEncoder()
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    def train(self, data_path: str, model_save_path: str, epochs: int = 5) -> dict:
        """Train the intent classification model"""
        try:
            # Load and preprocess data
            with open(data_path, 'r') as f:
                import json
                data = json.load(f)

            texts, labels = self.preprocessor.preprocess_intent_data(data)

            # Encode labels
            encoded_labels = self.label_encoder.fit_transform(labels)
            num_classes = len(self.label_encoder.classes_)

            # Tokenize texts
            encodings = self.tokenizer(
                texts,
                truncation=True,
                padding=True,
                max_length=128,
                return_tensors='pt'
            )

            # Create dataset
            dataset = TensorDataset(
                encodings['input_ids'],
                encodings['attention_mask'],
                torch.tensor(encoded_labels)
            )

            # Split data
            train_size = int(0.8 * len(dataset))
            test_size = len(dataset) - train_size
            train_dataset, test_dataset = torch.utils.data.random_split(
                dataset, [train_size, test_size]
            )

            train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
            test_loader = DataLoader(test_dataset, batch_size=32)

            # Initialize model
            model = BertForSequenceClassification.from_pretrained(
                'bert-base-uncased',
                num_labels=num_classes
            ).to(self.device)

            optimizer = AdamW(model.parameters(), lr=2e-5)

            # Training loop
            for epoch in range(epochs):
                model.train()
                total_loss = 0

                for batch in train_loader:
                    input_ids, attention_mask, labels = [b.to(self.device) for b in batch]

                    optimizer.zero_grad()
                    outputs = model(input_ids, attention_mask=attention_mask, labels=labels)
                    loss = outputs.loss
                    loss.backward()
                    optimizer.step()

                    total_loss += loss.item()

                avg_loss = total_loss / len(train_loader)
                logger.info(f"Epoch {epoch + 1}/{epochs}, Loss: {avg_loss:.4f}")

                # Evaluate
                accuracy = self.evaluate_model(model, test_loader)
                logger.info(f"Epoch {epoch + 1} Accuracy: {accuracy:.4f}")

            # Save model
            model.save_pretrained(model_save_path)
            self.tokenizer.save_pretrained(model_save_path)

            # Save label encoder
            import joblib
            joblib.dump(self.label_encoder, f"{model_save_path}/label_encoder.pkl")

            return {
                'success': True,
                'num_classes': num_classes,
                'classes': self.label_encoder.classes_.tolist(),
                'final_accuracy': accuracy
            }

        except Exception as e:
            logger.error(f"Training failed: {str(e)}")
            return {'success': False, 'error': str(e)}

    def evaluate_model(self, model, test_loader) -> float:
        """Evaluate model on test set"""
        model.eval()
        correct = 0
        total = 0

        with torch.no_grad():
            for batch in test_loader:
                input_ids, attention_mask, labels = [b.to(self.device) for b in batch]
                outputs = model(input_ids, attention_mask=attention_mask)
                predictions = torch.argmax(outputs.logits, dim=-1)
                correct += (predictions == labels).sum().item()
                total += labels.size(0)

        return correct / total if total > 0 else 0