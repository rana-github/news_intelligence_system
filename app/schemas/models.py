from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class Analog(BaseModel):
    text: str
    company: str | None = None
    direction: str | None = None
    confidence: float | None = None

class RawEvent(BaseModel):
    event_id: str = Field(..., description="Unique identifier for the event")
    text: str = Field(..., description="Raw text of the news article or event")
    source: Optional[str] = Field(None, description="Source of the news article")

class Signal(BaseModel):
    company: str = Field(..., description="Company name associated with the signal")
    event_type: str = Field(..., description="Type of the event (e.g., earnings, M&A, etc.)")
    sentiment: Optional[float] = Field(ge=-1, le=1, description="Sentiment score associated with the signal")
    impact_level: Literal["low", "medium", "high"] = Field(..., description="Impact level of the signal on the company")

class EnrichedSignal(BaseModel):
    signal: Signal = Field(..., description="The original signal extracted from the raw event")
    context: dict = Field(None, description="Additional context or information related to the signal")
    analogs: list[Analog] = Field(None, description="List of analogous signals from the past for comparison")

class Prediction(BaseModel):
    direction: Literal["up", "down", "neutral"] = Field(..., description="Predicted direction of the stock price movement")
    magnitude: Optional[str] = Field(None, description="Predicted magnitude of the stock price movement")
    timeframe: Optional[str] = Field(None, description="Timeframe for the prediction (e.g., 1 day, 1 week, etc.)")
    confidence: Optional[float] = Field(ge=0, le=1, description="Confidence score of the prediction")
    reasoning: Optional[str] = Field(None, description="Explanation or reasoning behind the prediction")

class Decision(BaseModel):
    alert: bool = Field(..., description="Whether to trigger an alert based on the prediction")
    priority: Optional[Literal["low", "medium", "high"]] = Field(None, description="Priority level of the alert")
    message: Optional[str] = Field(None, description="Message or recommendation to be sent to the user")

