from typing import Optional
from sqlmodel import SQLModel, Field

class Match(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    tournament_id: int = Field(foreign_key="tournament.id")

    # "KNOCKOUT" (no começo)
    stage: str = "KNOCKOUT"

    round: int = 1
    index_in_round: int = 0

    candidate_a_id: int = Field(foreign_key="candidate.id")
    candidate_b_id: int = Field(foreign_key="candidate.id")

    winner_id: Optional[int] = Field(default=None, foreign_key="candidate.id")
