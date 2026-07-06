# Emotion Dataset Preparation
from datasets import load_dataset
import json

def prepare_emotion_dataset():
    """Prepare GoEmotions dataset for training"""
    # Load GoEmotions
    dataset = load_dataset("go_emotions", "simplified", trust_remote_code=True)
    
    # Map to our 28 emotion categories
    emotion_labels = [
        "admiration", "amusement", "approval", "caring", "confusion", "curiosity",
        "desire", "disappointment", "disapproval", "disgust", "embarrassment",
        "excitement", "fear", "gratitude", "grief", "joy", "love", "nervousness",
        "optimism", "pride", "realization", "relief", "remorse", "sadness",
        "surprise", "neutral", "anger", "annoyance"
    ]
    
    # Format for training
    formatted = []
    for split in ["train", "validation", "test"]:
        for sample in dataset[split]:
            emotions = [emotion_labels[i] for i in sample["labels"]]
            formatted.append({
                "text": sample["text"],
                "emotions": emotions,
                "primary_emotion": emotions[0] if emotions else "neutral"
            })
    
    # Save
    with open("emotion_training_data.json", "w") as f:
        json.dump(formatted, f, indent=2)
    
    return len(formatted)

if __name__ == "__main__":
    count = prepare_emotion_dataset()
    print(f"Prepared {count} emotion examples")