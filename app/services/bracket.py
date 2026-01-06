# app/services/bracket.py
import random
from typing import List, Tuple

def make_knockout_pairs(candidate_ids: List[int]) -> List[Tuple[int, int]]:
    ids = list(candidate_ids)
    random.shuffle(ids)

    # se ímpar, dá bye duplicando o último (o router vai marcar winner automático)
    if len(ids) % 2 == 1:
        ids.append(ids[-1])

    pairs = []
    for i in range(0, len(ids), 2):
        pairs.append((ids[i], ids[i + 1]))
    return pairs
