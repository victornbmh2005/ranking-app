from sqlmodel import SQLModel, Field

class Participant(SQLModel, table=True):
    tournament_id: int = Field(foreign_key="tournament.id", primary_key=True)
    candidate_id: int = Field(foreign_key="candidate.id", primary_key=True)
