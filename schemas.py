from typing import Literal, List
from pydantic import BaseModel, Field

SignalCategory = Literal[
    "Transcript (Pedagogy & Dialogue)",
    "Audio (Tone & Participation)",
    "Video (Camera & Body Language)",
    "Screen-Signals (Slides & Interactivity)",
]


class Observation(BaseModel):
    timestamp: str = Field(description="Timestamp in MM:SS format where this event occurs")
    signal: SignalCategory
    finding: str = Field(description="Specific, concrete observation grounded in the recording")


class ClassAssessment(BaseModel):
    overall_rating: Literal["Poor", "Average", "Good", "Excellent"]
    summary: str = Field(description="2-3 sentence executive summary justifying the overall rating")
    transcript_score: int = Field(description="Score 1-10 for questioning, clarity, and reinforcement")
    audio_score: int = Field(description="Score 1-10 for vocal warmth, student talk-time, and pacing")
    video_score: int = Field(description="Score 1-10 for teacher expressiveness and student engagement")
    screen_score: int = Field(description="Score 1-10 for slide clarity, visual aids, and interactivity")
    strengths: List[Observation]
    improvements: List[Observation]
