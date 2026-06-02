from pydantic import BaseModel, Field
from typing import List


class PredictRequest(BaseModel):
    features: List[float] | List[List[float]] = Field(..., description="Either a single 16-d vector or a batch.")


class PredictResponse(BaseModel):
    pred: List[int]
    conf: List[float]
    probs: List[List[float]]


class HealthResponse(BaseModel):
    status: str
    model_ready: bool
