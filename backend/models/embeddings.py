from sentence_transformers import SentenceTransformer
import numpy as np

# Global model instance
model = None

def load_model():
    """Load the Sentence-BERT model"""
    global model
    if model is None:
        print("Loading Sentence-BERT model...")
        model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✅ Model loaded successfully")
    return model

def get_embedding(text):
    """Get embedding for a single text"""
    if model is None:
        load_model()
    
    # Clean text
    text = text.strip()
    if len(text) > 500:
        text = text[:500]
    
    # Generate embedding
    embedding = model.encode(text)
    return embedding
