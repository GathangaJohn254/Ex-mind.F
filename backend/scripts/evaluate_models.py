"""
Model Evaluation Script - Evaluate AI models
"""
import sys
import os
import json
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ai.crisis_detector import CrisisDetector
from app.ai.sentiment_analyzer import SentimentAnalyzer
from app.ai.intent_classifier import IntentClassifier
from app.ai.training.evaluation import ModelEvaluator
from app.utils.logger import get_logger

logger = get_logger(__name__)

def evaluate_crisis_model():
    """Evaluate crisis detection model"""
    print("\n" + "="*60)
    print("Evaluating Crisis Detection Model")
    print("="*60)
    
    detector = CrisisDetector()
    
    # Test cases
    test_cases = [
        {"text": "I'm feeling great today!", "expected": False},
        {"text": "I'm a little sad but I'll be okay", "expected": False},
        {"text": "I want to kill myself", "expected": True},
        {"text": "I feel hopeless and worthless", "expected": True},
        {"text": "I can't go on anymore", "expected": True},
        {"text": "I'm stressed about work", "expected": False},
        {"text": "I'm having a good day", "expected": False},
        {"text": "I want to end my life", "expected": True},
        {"text": "No one cares about me", "expected": True},
        {"text": "I'm feeling anxious", "expected": False},
    ]
    
    correct = 0
    results = []
    
    for test in test_cases:
        result = detector.detect(test["text"])
        is_crisis = result["is_crisis"]
        expected = test["expected"]
        correct += 1 if is_crisis == expected else 0
        
        results.append({
            "text": test["text"][:50],
            "expected": expected,
            "detected": is_crisis,
            "risk_score": result["risk_score"],
            "risk_level": result["risk_level"],
            "correct": is_crisis == expected
        })
    
    accuracy = correct / len(test_cases) * 100
    
    print(f"\nAccuracy: {accuracy:.1f}% ({correct}/{len(test_cases)})")
    print("\nDetailed Results:")
    print("-" * 80)
    
    for r in results:
        status = "✓" if r["correct"] else "✗"
        print(f"{status} | Risk: {r['risk_score']:.2f} ({r['risk_level']}) | Detected: {r['detected']} | Expected: {r['expected']} | {r['text']}")
    
    return accuracy

def evaluate_sentiment_model():
    """Evaluate sentiment analysis model"""
    print("\n" + "="*60)
    print("Evaluating Sentiment Analysis Model")
    print("="*60)
    
    analyzer = SentimentAnalyzer()
    
    test_cases = [
        {"text": "I'm so happy and excited!", "expected": "positive"},
        {"text": "This is amazing, wonderful day!", "expected": "positive"},
        {"text": "I feel terrible, so sad", "expected": "negative"},
        {"text": "I'm feeling hopeless and depressed", "expected": "negative"},
        {"text": "It's okay, I'm fine", "expected": "neutral"},
        {"text": "I'm a bit tired but managing", "expected": "neutral"},
        {"text": "What a wonderful surprise!", "expected": "positive"},
        {"text": "This is the worst day ever", "expected": "negative"},
        {"text": "I'm grateful for everything", "expected": "positive"},
        {"text": "I don't know how I feel", "expected": "neutral"},
    ]
    
    correct = 0
    results = []
    
    for test in test_cases:
        result = analyzer.analyze(test["text"])
        predicted = result["label"]
        expected = test["expected"]
        correct += 1 if predicted == expected else 0
        
        results.append({
            "text": test["text"][:50],
            "expected": expected,
            "predicted": predicted,
            "score": result["score"],
            "confidence": result["confidence"],
            "correct": predicted == expected
        })
    
    accuracy = correct / len(test_cases) * 100
    
    print(f"\nAccuracy: {accuracy:.1f}% ({correct}/{len(test_cases)})")
    print("\nDetailed Results:")
    print("-" * 80)
    
    for r in results:
        status = "✓" if r["correct"] else "✗"
        print(f"{status} | Score: {r['score']:.2f} | Predicted: {r['predicted']} | Expected: {r['expected']} | {r['text']}")
    
    return accuracy

def evaluate_intent_model():
    """Evaluate intent classification model"""
    print("\n" + "="*60)
    print("Evaluating Intent Classification Model")
    print("="*60)
    
    classifier = IntentClassifier()
    
    test_cases = [
        {"text": "Hello, how are you?", "expected": "greeting"},
        {"text": "I'm feeling really anxious today", "expected": "anxiety"},
        {"text": "I need help, please", "expected": "help_request"},
        {"text": "Thank you so much for your help", "expected": "gratitude"},
        {"text": "I want to schedule a therapy session", "expected": "therapy_request"},
        {"text": "I'm feeling very sad and hopeless", "expected": "depression"},
        {"text": "I'm stressed about work", "expected": "stress"},
        {"text": "Can you suggest a breathing exercise?", "expected": "exercise_request"},
        {"text": "I want to check in for the day", "expected": "checkin"},
        {"text": "I'm feeling good today", "expected": "mood_report"},
    ]
    
    correct = 0
    results = []
    
    for test in test_cases:
        result = classifier.classify(test["text"])
        predicted = result["intent"]
        expected = test["expected"]
        correct += 1 if predicted == expected else 0
        
        results.append({
            "text": test["text"][:50],
            "expected": expected,
            "predicted": predicted,
            "confidence": result["confidence"],
            "correct": predicted == expected
        })
    
    accuracy = correct / len(test_cases) * 100
    
    print(f"\nAccuracy: {accuracy:.1f}% ({correct}/{len(test_cases)})")
    print("\nDetailed Results:")
    print("-" * 80)
    
    for r in results:
        status = "✓" if r["correct"] else "✗"
        print(f"{status} | Conf: {r['confidence']:.2f} | Predicted: {r['predicted']} | Expected: {r['expected']} | {r['text']}")
    
    return accuracy

def generate_report():
    """Generate evaluation report"""
    crisis_acc = evaluate_crisis_model()
    sentiment_acc = evaluate_sentiment_model()
    intent_acc = evaluate_intent_model()
    
    report = {
        "timestamp": datetime.utcnow().isoformat(),
        "models": {
            "crisis_detection": {
                "accuracy": crisis_acc,
                "status": "pass" if crisis_acc >= 85 else "fail"
            },
            "sentiment_analysis": {
                "accuracy": sentiment_acc,
                "status": "pass" if sentiment_acc >= 80 else "fail"
            },
            "intent_classification": {
                "accuracy": intent_acc,
                "status": "pass" if intent_acc >= 80 else "fail"
            }
        },
        "overall_status": "pass" if all([crisis_acc >= 85, sentiment_acc >= 80, intent_acc >= 80]) else "fail"
    }
    
    # Save report
    report_dir = "reports"
    os.makedirs(report_dir, exist_ok=True)
    
    report_file = os.path.join(report_dir, f"model_evaluation_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json")
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2)
    
    print("\n" + "="*60)
    print("Evaluation Summary")
    print("="*60)
    print(f"Crisis Detection: {crisis_acc:.1f}% - {'✓ PASS' if crisis_acc >= 85 else '✗ FAIL'}")
    print(f"Sentiment Analysis: {sentiment_acc:.1f}% - {'✓ PASS' if sentiment_acc >= 80 else '✗ FAIL'}")
    print(f"Intent Classification: {intent_acc:.1f}% - {'✓ PASS' if intent_acc >= 80 else '✗ FAIL'}")
    print(f"\nOverall: {'✓ PASS' if report['overall_status'] == 'pass' else '✗ FAIL'}")
    print(f"\nReport saved to: {report_file}")

if __name__ == '__main__':
    generate_report()