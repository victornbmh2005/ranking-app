# app/routers/tournaments.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from sqlalchemy import delete

from app.core.database import get_session
from app.models.tournament import Tournament
from app.models.participant import Participant
from app.models.match import Match
from app.models.candidate import Candidate

from app.schemas.tournament import (
    TournamentCreate, TournamentRead,
    ParticipantsUpdate, ParticipantRead,
    MatchRead, StandingRow, CandidateMini
)

from app.services.bracket import make_knockout_pairs

router = APIRouter(prefix="/tournaments", tags=["Tournaments"])


def _candidate_mini(c: Candidate) -> CandidateMini:
    return CandidateMini(
        id=c.id,
        type=c.type,
        name=c.name,
        image_url=c.image_url,
        youtube_url=c.youtube_url,
    )


@router.get("", response_model=list[TournamentRead])
def list_tournaments(session: Session = Depends(get_session)):
    items = session.exec(select(Tournament).order_by(Tournament.id.desc())).all()
    return items


@router.post("", response_model=TournamentRead, status_code=status.HTTP_201_CREATED)
def create_tournament(payload: TournamentCreate, session: Session = Depends(get_session)):
    t = Tournament(
        name=payload.name.strip(),
        candidate_type=payload.candidate_type,
        format=payload.format,
        status="DRAFT",
    )
    session.add(t)
    session.commit()
    session.refresh(t)
    return t


@router.delete("/{tournament_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tournament(tournament_id: int, session: Session = Depends(get_session)):
    t = session.get(Tournament, tournament_id)
    if not t:
        raise HTTPException(status_code=404, detail="Tournament not found")

    # limpa dependências (pra não sobrar lixo)
    session.exec(delete(Match).where(Match.tournament_id == tournament_id))
    session.exec(delete(Participant).where(Participant.tournament_id == tournament_id))
    session.delete(t)
    session.commit()
    return None


@router.get("/{tournament_id}/participants", response_model=list[ParticipantRead])
def list_participants(tournament_id: int, session: Session = Depends(get_session)):
    t = session.get(Tournament, tournament_id)
    if not t:
        raise HTTPException(404, "Tournament not found")

    items = session.exec(
        select(Participant).where(Participant.tournament_id == tournament_id)
    ).all()
    return items


@router.put("/{tournament_id}/participants", response_model=list[ParticipantRead])
def set_participants(tournament_id: int, payload: ParticipantsUpdate, session: Session = Depends(get_session)):
    t = session.get(Tournament, tournament_id)
    if not t:
        raise HTTPException(404, "Tournament not found")

    # trocar participantes => apaga matches existentes
    session.exec(delete(Match).where(Match.tournament_id == tournament_id))
    session.exec(delete(Participant).where(Participant.tournament_id == tournament_id))
    session.commit()

    ids = payload.candidate_ids or []
    if ids:
        candidates = session.exec(select(Candidate).where(Candidate.id.in_(ids))).all()
        if len(candidates) != len(set(ids)):
            raise HTTPException(400, "Algum candidate_id não existe")

        # valida tipo
        for c in candidates:
            if c.type != t.candidate_type:
                raise HTTPException(
                    400,
                    f"Candidate #{c.id} é {c.type} e o campeonato é {t.candidate_type}"
                )

        # cria participantes
        for cid in ids:
            session.add(Participant(tournament_id=tournament_id, candidate_id=cid))

    session.commit()

    items = session.exec(
        select(Participant).where(Participant.tournament_id == tournament_id)
    ).all()

    return items


def _match_read(session: Session, m: Match) -> MatchRead:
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
        candidate_a=_candidate_mini(a),
        candidate_b=_candidate_mini(b),
        winner=_candidate_mini(w) if w else None,
    )


@router.post("/{tournament_id}/generate-matches", response_model=list[MatchRead])
def generate_matches(tournament_id: int, session: Session = Depends(get_session)):
    t = session.get(Tournament, tournament_id)
    if not t:
        raise HTTPException(404, "Tournament not found")

    participants = session.exec(
        select(Participant).where(Participant.tournament_id == tournament_id)
    ).all()

    if len(participants) < 2:
        raise HTTPException(400, "Precisa de pelo menos 2 participantes")

    candidate_ids = [p.candidate_id for p in participants]

    # apaga matches antigos
    session.exec(delete(Match).where(Match.tournament_id == tournament_id))
    session.commit()

    pairs = make_knockout_pairs(candidate_ids)

    created = []
    for idx, (a_id, b_id) in enumerate(pairs):
        m = Match(
            tournament_id=tournament_id,
            stage="KNOCKOUT",
            round=1,
            index_in_round=idx,
            candidate_a_id=a_id,
            candidate_b_id=b_id,
            winner_id=None,
        )

        # bye simples: se a==b, marca vencedor automático
        if a_id == b_id:
            m.winner_id = a_id

        session.add(m)
        created.append(m)

    # atualiza status
    t.status = "RUNNING"
    session.add(t)

    session.commit()

    matches = session.exec(select(Match).where(Match.tournament_id == tournament_id)).all()
    return [_match_read(session, m) for m in matches]


@router.get("/{tournament_id}/matches", response_model=list[MatchRead])
def list_matches(tournament_id: int, session: Session = Depends(get_session)):
    t = session.get(Tournament, tournament_id)
    if not t:
        raise HTTPException(404, "Tournament not found")

    matches = session.exec(
        select(Match).where(Match.tournament_id == tournament_id).order_by(Match.round, Match.index_in_round)
    ).all()

    return [_match_read(session, m) for m in matches]


@router.get("/{tournament_id}/standings", response_model=list[StandingRow])
def standings(tournament_id: int, session: Session = Depends(get_session)):
    t = session.get(Tournament, tournament_id)
    if not t:
        raise HTTPException(404, "Tournament not found")

    # pega participantes
    participants = session.exec(
        select(Participant).where(Participant.tournament_id == tournament_id)
    ).all()
    candidate_ids = [p.candidate_id for p in participants]

    wins = {cid: 0 for cid in candidate_ids}

    matches = session.exec(select(Match).where(Match.tournament_id == tournament_id)).all()
    for m in matches:
        if m.winner_id is not None:
            wins[m.winner_id] = wins.get(m.winner_id, 0) + 1

    # monta resposta
    rows = []
    for cid in candidate_ids:
        c = session.get(Candidate, cid)
        rows.append(StandingRow(candidate=_candidate_mini(c), wins=wins.get(cid, 0)))

    rows.sort(key=lambda r: r.wins, reverse=True)
    return rows
