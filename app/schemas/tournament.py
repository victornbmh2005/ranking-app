# app/schemas/tournament.py
from typing import List, Optional, Literal
from pydantic import BaseModel, Field

CandidateType = Literal["IMAGE", "YOUTUBE"]

class TournamentCreate(BaseModel):
    name: str = Field(min_length=1)
    candidate_type: CandidateType
    format: str = Field(default="KNOCKOUT")  # "KNOCKOUT" por enquanto

class TournamentRead(BaseModel):
    id: int
    name: str
    candidate_type: CandidateType
    format: str
    status: str

class ParticipantsUpdate(BaseModel):
    candidate_ids: List[int] = Field(default_factory=list)

class ParticipantRead(BaseModel):
    tournament_id: int
    candidate_id: int

class CandidateMini(BaseModel):
    id: int
    type: CandidateType
    name: str
    image_url: Optional[str] = None
    youtube_url: Optional[str] = None

class MatchRead(BaseModel):
    id: int
    tournament_id: int
    stage: str
    round: int
    index_in_round: int
    candidate_a_id: int
    candidate_b_id: int
    winner_id: Optional[int] = None

    # extras pro front
    candidate_a: CandidateMini
    candidate_b: CandidateMini
    winner: Optional[CandidateMini] = None

class SetWinner(BaseModel):
    winner_id: int

class StandingRow(BaseModel):
    candidate: CandidateMini
    wins: int
