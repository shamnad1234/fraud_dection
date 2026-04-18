from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from backend.schemas import TransactionRequest, PredictionResponse, HealthResponse
from backend import model as ml


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load ML model on startup."""
    ml.load_model()
    print("[OK] Fraud detection model loaded successfully.")
    yield
    print("[--] Shutting down.")


app = FastAPI(
    title="Fraud Detection API",
    description="Real-time credit card fraud detection powered by a Decision Tree classifier.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Check API and model health."""
    return HealthResponse(
        status="ok",
        model_loaded=ml._model is not None,
        version="1.0.0",
    )


@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict_fraud(transaction: TransactionRequest):
    """
    Predict whether a credit card transaction is fraudulent.

    - **cc_num**: Credit card number
    - **category**: Merchant category
    - **amt**: Transaction amount (USD)
    - **gender**: Cardholder gender (M/F)
    - **zip**: Cardholder ZIP code
    - **states**: US state abbreviation
    - **minutes_trans**: Minutes elapsed since last transaction
    """
    try:
        result = ml.predict(
            cc_num=transaction.cc_num,
            category=transaction.category,
            amt=transaction.amt,
            gender=transaction.gender,
            zip_code=transaction.zip,
            state=transaction.states,
            minutes_trans=transaction.minutes_trans,
        )
        return PredictionResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")
