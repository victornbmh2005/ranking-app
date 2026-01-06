export function nextPow2(n) {
  let p = 1;
  while (p < n) p *= 2;
  return p;
}

export function buildInitialBracket(candidateIds) {
  const ids = [...candidateIds];
  const size = nextPow2(ids.length || 1);

  while (ids.length < size) ids.push(null);

  const round1 = [];
  for (let i = 0; i < ids.length; i += 2) {
    round1.push({ a: ids[i], b: ids[i + 1], winner: null });
  }

  return [round1]; // array de rounds
}

export function buildNextRound(prevRound) {
  if (!prevRound || prevRound.length < 2) return null;

  const next = [];
  for (let i = 0; i < prevRound.length; i += 2) {
    const left = prevRound[i];
    const right = prevRound[i + 1];
    if (!right) break;

    next.push({
      a: left.winner,
      b: right.winner,
      winner: null
    });
  }

  return next.length ? next : null;
}
