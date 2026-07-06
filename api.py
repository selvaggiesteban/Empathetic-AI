# Empathetic AI API
from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSequenceClassification, AutoModelForCausalLM
import torch
import torch.nn.functional as F
import time

app = FastAPI(title="Empathetic Response AI", version="1.0.0")

EMOTIONS = ["admiration", "amusement", "approval", "caring", "confusion", "curiosity",
            "desire", "disappointment", "disapproval", "disgust", "embarrassment",
            "excitement", "fear", "gratitude", "grief", "joy", "love", "nervousness",
            "optimism", "pride", "realization", "relief", "remorse", "sadness",
            "surprise", "neutral", "anger", "annoyance"]

class EmpathyRequest(BaseModel):
    text: str
    context: str = ""

class EmpathyResponse(BaseModel):
    detected_emotion: str
    emotion_scores: dict
    empathetic_response: str
    tone: str
    suggestions: list
    latency_ms: float

# Load models (using HuggingFace directly, no OpenAI needed)
EMOTION_MODEL = "j-hartmann/emotion-english-distilroberta-base"
RESPONSE_MODEL = "gpt2"

emotion_tokenizer = AutoTokenizer.from_pretrained(EMOTION_MODEL)
emotion_classifier = AutoModelForSequenceClassification.from_pretrained(EMOTION_MODEL)

response_tokenizer = AutoTokenizer.from_pretrained(RESPONSE_MODEL)
response_model = AutoModelForCausalLM.from_pretrained(RESPONSE_MODEL)

@app.post("/analyze", response_model=EmpathyResponse)
async def analyze_empathy(request: EmpathyRequest):
    start = time.time()
    
    # Detect emotion
    inputs = emotion_tokenizer(request.text, return_tensors="pt", truncation=True, max_length=512)
    with torch.no_grad():
        outputs = emotion_classifier(**inputs)
        probs = F.softmax(outputs.logits, dim=-1)
    
    top_emotion_idx = torch.argmax(probs).item()
    top_emotion = EMOTIONS[top_emotion_idx]
    emotion_scores = {EMOTIONS[i]: round(probs[0][i].item(), 3) for i in range(len(EMOTIONS))}
    
    # Generate empathetic response
    prompt = f"User is feeling {top_emotion}. Respond with empathy and support.\n\nUser: {request.text}\nSupportive response:"
    
    inputs = response_tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True)
    with torch.no_grad():
        outputs = response_model.generate(
            **inputs,
            max_new_tokens=150,
            temperature=0.7,
            do_sample=True,
            top_p=0.95,
            pad_token_id=response_tokenizer.eos_token_id
        )
    
    response = response_tokenizer.decode(outputs[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    
    latency = (time.time() - start) * 1000
    
    return EmpathyResponse(
        detected_emotion=top_emotion,
        emotion_scores=dict(sorted(emotion_scores.items(), key=lambda x: x[1], reverse=True)[:5]),
        empathetic_response=response.strip(),
        tone="supportive",
        suggestions=["Listen actively", "Validate feelings", "Offer support"],
        latency_ms=round(latency, 2)
    )

@app.get("/emotions")
async def list_emotions():
    return {"emotions": EMOTIONS, "count": len(EMOTIONS)}

@app.get("/health")
async def health():
    return {"status": "healthy", "emotion_model": EMOTION_MODEL, "response_model": RESPONSE_MODEL}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)