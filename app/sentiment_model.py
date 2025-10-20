# app/sentiment_model.py
import joblib
import numpy as np
from sentence_transformers import SentenceTransformer
from pathlib import Path
import json

MODEL_DIR = Path(__file__).resolve().parent.parent / "model"
MODEL_PATH = MODEL_DIR / "xgboost_model.joblib"
META_PATH = MODEL_DIR / "xgboost_meta.json"

bundle = joblib.load(MODEL_PATH)
meta = json.load(open(META_PATH, "r", encoding="utf-8"))
emb_model = SentenceTransformer(bundle["emb_model"], device="cpu")
clf = bundle["clf"]
NEG_THRESHOLD = meta.get("best_neg_threshold", 0.5)

def predict_sentiment(text: str):
    emb = emb_model.encode([text])
    p_pos = clf.predict_proba(emb)[:, 1][0]
    p_neg = 1 - p_pos
    label = "NEG" if p_neg >= NEG_THRESHOLD else "POS"
    return label, float(p_neg), float(p_pos)
