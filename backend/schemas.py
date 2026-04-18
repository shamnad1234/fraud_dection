from pydantic import BaseModel, Field
from typing import Literal


class TransactionRequest(BaseModel):
    cc_num: int = Field(..., description="Credit card number (numeric)", example=4532015112830366)
    category: Literal[
        "grocery_pos", "entertainment", "food_dining", "gas_transport",
        "health_fitness", "home", "kids_pets", "misc_net", "misc_pos",
        "personal_care", "shopping_net", "shopping_pos", "travel"
    ] = Field(..., description="Merchant category")
    amt: float = Field(..., gt=0, description="Transaction amount in USD", example=149.62)
    gender: Literal["M", "F"] = Field(..., description="Cardholder gender")
    zip: int = Field(..., description="Cardholder ZIP code", example=28277)
    states: str = Field(..., description="US state abbreviation (e.g. TX)", example="TX")
    minutes_trans: float = Field(..., ge=0, description="Minutes since last transaction", example=25.0)


class PredictionResponse(BaseModel):
    is_fraud: bool
    label: str
    confidence: float
    fraud_probability: float
    prediction_raw: str


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    version: str
