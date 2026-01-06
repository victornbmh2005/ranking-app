from typing import Optional, Literal
from pydantic import BaseModel, HttpUrl, field_validator


CandidateType = Literal["IMAGE", "YOUTUBE"]


class CandidateCreate(BaseModel):
    type: CandidateType
    name: str
    image_url: Optional[HttpUrl] = None
    youtube_url: Optional[HttpUrl] = None

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("name cannot be empty")
        return v

    @field_validator("image_url")
    @classmethod
    def image_url_required_for_image(cls, v, info):
        # validação cruzada: para IMAGE precisa image_url
        if info.data.get("type") == "IMAGE" and not v:
            raise ValueError("IMAGE candidates require image_url")
        return v

    @field_validator("youtube_url")
    @classmethod
    def youtube_url_required_for_youtube(cls, v, info):
        # validação cruzada: para YOUTUBE precisa youtube_url
        if info.data.get("type") == "YOUTUBE" and not v:
            raise ValueError("YOUTUBE candidates require youtube_url")
        return v


class CandidateUpdate(BaseModel):
    name: Optional[str] = None
    image_url: Optional[HttpUrl] = None
    youtube_url: Optional[HttpUrl] = None

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        if not v:
            raise ValueError("name cannot be empty")
        return v


class CandidateRead(BaseModel):
    id: int
    type: CandidateType
    name: str
    image_url: Optional[str] = None
    youtube_url: Optional[str] = None
