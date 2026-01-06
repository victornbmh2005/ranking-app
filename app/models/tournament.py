from typing import Optional
from sqlmodel import SQLModel, Field

class Tournament(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    name: str

    # "IMAGE" ou "YOUTUBE" (define quais candidatos podem participar)
    candidate_type: str

    # "KNOCKOUT" | "GROUPS" | "LEAGUE"
    format: str

    # "DRAFT" | "RUNNING" | "FINISHED"
    status: str = "DRAFT"
