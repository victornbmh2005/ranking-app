from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.database import get_session
from app.models.candidate import Candidate
from app.schemas.candidate import CandidateCreate, CandidateUpdate, CandidateRead

router = APIRouter(prefix="/candidates", tags=["Candidates"])


@router.post("", response_model=CandidateRead, status_code=status.HTTP_201_CREATED)
def create_candidate(payload: CandidateCreate, session: Session = Depends(get_session)):
    candidate = Candidate(
        type=payload.type,
        name=payload.name.strip(),
        image_url=str(payload.image_url) if payload.image_url else None,
        youtube_url=str(payload.youtube_url) if payload.youtube_url else None,
    )

    session.add(candidate)
    session.commit()
    session.refresh(candidate)
    return candidate


@router.get("", response_model=list[CandidateRead])
def list_candidates(
    type: str | None = None,
    q: str | None = None,
    session: Session = Depends(get_session),
):
    stmt = select(Candidate)

    if type:
        stmt = stmt.where(Candidate.type == type)

    if q:
        stmt = stmt.where(Candidate.name.contains(q))

    return session.exec(stmt).all()


@router.get("/{candidate_id}", response_model=CandidateRead)
def get_candidate(candidate_id: int, session: Session = Depends(get_session)):
    candidate = session.get(Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate


@router.put("/{candidate_id}", response_model=CandidateRead)
def update_candidate(candidate_id: int, payload: CandidateUpdate, session: Session = Depends(get_session)):
    candidate = session.get(Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    if payload.name is not None:
        candidate.name = payload.name.strip()

    # Regra simples: você pode editar urls livremente
    if payload.image_url is not None:
        candidate.image_url = str(payload.image_url)
    if payload.youtube_url is not None:
        candidate.youtube_url = str(payload.youtube_url)

    session.add(candidate)
    session.commit()
    session.refresh(candidate)
    return candidate


@router.delete("/{candidate_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_candidate(candidate_id: int, session: Session = Depends(get_session)):
    candidate = session.get(Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    session.delete(candidate)
    session.commit()
    return None
