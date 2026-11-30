/* Utilidades puras */
/** Reparte `total` entre `n` partes enteras; el resto va a los primeros */
export function splitAmount(total, n) {
  if (n < 1) return [];
  const base = Math.floor(total / n), extra = total - base * n;
  return Array.from({ length: n }, (_, i) => base + (i < extra ? 1 : 0));
}
