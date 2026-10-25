/**
 * Client-side ensemble weight calculator.
 * Strictly mirrors backend math for sub-millisecond instant feedback while debouncing API updates.
 */

export type WeightFormula = 'linear' | 'geometric' | 'borda' | 'softmax_z'

export function computeClientWeights(
  prior: number[],
  vHat: number[],
  alpha: number,
  formula: WeightFormula = 'linear',
  temperature: number = 1.0
): number[] {
  const n = prior.length
  if (n === 0 || vHat.length !== n) return []

  // Exact boundary conditions
  if (alpha === 0.0 && formula === 'linear') {
    const s = vHat.reduce((a, b) => a + b, 0)
    return s > 0 ? vHat.map(x => x / s) : new Array(n).fill(1 / n)
  }
  if (alpha === 1.0 && formula === 'linear') {
    const s = prior.reduce((a, b) => a + b, 0)
    return s > 0 ? prior.map(x => x / s) : new Array(n).fill(1 / n)
  }

  const rawWeights: number[] = new Array(n).fill(0)

  if (formula === 'linear') {
    for (let i = 0; i < n; i++) {
      rawWeights[i] = Math.max(0, alpha * prior[i] + (1 - alpha) * vHat[i])
    }
  } else if (formula === 'geometric') {
    const eps = 1e-6
    for (let i = 0; i < n; i++) {
      const p = Math.max(eps, prior[i])
      const v = Math.max(eps, vHat[i])
      rawWeights[i] = Math.pow(p, alpha) * Math.pow(v, 1 - alpha)
    }
  } else if (formula === 'borda') {
    // Rank descending: highest value gets rank n, lowest gets 1
    const getRanks = (arr: number[]) => {
      const indexed = arr.map((val, idx) => ({ val, idx }))
      indexed.sort((a, b) => a.val - b.val)
      const ranks = new Array(n)
      for (let r = 0; r < n; r++) {
        ranks[indexed[r].idx] = r + 1
      }
      return ranks
    }
    const rPrior = getRanks(prior)
    const rV = getRanks(vHat)
    for (let i = 0; i < n; i++) {
      rawWeights[i] = alpha * rPrior[i] + (1 - alpha) * rV[i]
    }
  } else if (formula === 'softmax_z') {
    const zScore = (arr: number[]) => {
      const mean = arr.reduce((a, b) => a + b, 0) / arr.length
      const variance = arr.reduce((a, b) => a + Math.pow(b - mean, 2), 0) / arr.length
      const std = Math.sqrt(variance)
      if (std < 1e-9) return new Array(arr.length).fill(0)
      return arr.map(x => (x - mean) / std)
    }
    const zP = zScore(prior)
    const zV = zScore(vHat)
    const zCombined = new Array(n)
    for (let i = 0; i < n; i++) {
      zCombined[i] = (alpha * zP[i] + (1 - alpha) * zV[i]) / temperature
    }
    const maxZ = Math.max(...zCombined)
    const exps = zCombined.map(z => Math.exp(z - maxZ))
    const sumExps = exps.reduce((a, b) => a + b, 0)
    return exps.map(e => e / sumExps)
  }

  const sum = rawWeights.reduce((a, b) => a + b, 0)
  if (sum <= 0) return new Array(n).fill(1 / n)
  return rawWeights.map(w => w / sum)
}
