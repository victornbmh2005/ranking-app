from typing import Optional
from sqlmodel import SQLModel, Field


class Candidate(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    # "IMAGE" ou "YOUTUBE"
    type: str
    name: str

    # Para IMAGE
    image_url: Optional[str] = None

    # Para YOUTUBE
    youtube_url: Optional[str] = None
