# app/routers/matches.py
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app.core.database import get_session
from app.models.match import Match
from app.models.candidate import Candidate
from app.schemas.tournament import MatchRead, SetWinner, CandidateMini

router = APIRouter(prefix="/matches", tags=["Matches"])


def _mini(c: Candidate) -> CandidateMini:
    return CandidateMini(
        id=c.id,
        type=c.type,
        name=c.name,
        image_url=c.image_url,
        youtube_url=c.youtube_url,
    )


@router.post("/{match_id}/winner", response_model=MatchRead)
def set_winner(match_id: int, payload: SetWinner, session: Session = Depends(get_session)):
    m = session.get(Match, match_id)
    if not m:
        raise HTTPException(404, "Match not found")

    if payload.winner_id not in (m.candidate_a_id, m.candidate_b_id):
        raise HTTPException(400, "winner_id deve ser candidate_a_id ou candidate_b_id")

    m.winner_id = payload.winner_id
    session.add(m)
    session.commit()
    session.refresh(m)

    a = session.get(Candidate, m.candidate_a_id)
    b = session.get(Candidate, m.candidate_b_id)
    w = session.get(Candidate, m.winner_id) if m.winner_id else None

    return MatchRead(
        id=m.id,
        tournament_id=m.tournament_id,
        stage=m.stage,
        round=m.round,
        index_in_round=m.index_in_round,
        candidate_a_id=m.candidate_a_id,
        candidate_b_id=m.candidate_b_id,
        winner_id=m.winner_id,
        candidate_a=_mini(a),
        candidate_b=_mini(b),
        winner=_mini(w) if w else None,
    )
