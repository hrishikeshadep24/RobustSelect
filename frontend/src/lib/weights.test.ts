import { describe, it, expect } from 'vitest'
import { computeClientWeights } from './weights'

describe('Ensemble Weights Client-Side Calculation', () => {
  const prior = [0.15, 0.12, 0.10, 0.25, 0.18, 0.20]
  const vHat = [0.10, 0.15, 0.20, 0.25, 0.15, 0.15]

  it('matches boundary condition alpha = 0.0 (CV-only)', () => {
    const weights = computeClientWeights(prior, vHat, 0.0, 'linear')
    expect(weights.length).toBe(6)
    for (let i = 0; i < 6; i++) {
      expect(weights[i]).toBeCloseTo(vHat[i], 5)
    }
  })

  it('matches boundary condition alpha = 1.0 (prior-only)', () => {
    const weights = computeClientWeights(prior, vHat, 1.0, 'linear')
    expect(weights.length).toBe(6)
    for (let i = 0; i < 6; i++) {
      expect(weights[i]).toBeCloseTo(prior[i], 5)
    }
  })

  it('computes linear combination at alpha = 0.25 (Nested LODO default)', () => {
    const weights = computeClientWeights(prior, vHat, 0.25, 'linear')
    // Expected: 0.25 * prior + 0.75 * vHat
    const expected = prior.map((p, i) => 0.25 * p + 0.75 * vHat[i])
    const sum = expected.reduce((a, b) => a + b, 0)
    for (let i = 0; i < 6; i++) {
      expect(weights[i]).toBeCloseTo(expected[i] / sum, 5)
    }
    expect(weights.reduce((a, b) => a + b, 0)).toBeCloseTo(1.0, 5)
  })

  it('verifies non-negativity and sum to 1.0 across formulas', () => {
    for (const formula of ['linear', 'geometric', 'borda', 'softmax_z'] as const) {
      const weights = computeClientWeights(prior, vHat, 0.5, formula)
      expect(weights.length).toBe(6)
      expect(weights.every(w => w >= 0)).toBe(true)
      expect(weights.reduce((a, b) => a + b, 0)).toBeCloseTo(1.0, 5)
    }
  })
})
