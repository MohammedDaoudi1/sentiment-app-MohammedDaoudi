from contextlib import asynccontextmanager
from fastapi import FastAPI
from api.schemas import PredictionRequest, PredictionResponse
from api.model import model, predict
from api.rag_router import router as rag_router
from rag.generate import RagPipeline

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.rag = RagPipeline()
    yield

app = FastAPI(title="Sentiment API", lifespan=lifespan)
app.include_router(rag_router)

@app.get("/health")
def health():
    return {
        "status": "OK",
        "model": f"tfidf-logreg (TP2, models/sentiment.joblib)"
    }

@app.post("/predict", response_model=PredictionResponse)
def predict_endpoint(request: PredictionRequest):
    result = predict(request.text)
    return {
        "text": request.text,
        "label": result["label"],
        "score": result["score"]
    }