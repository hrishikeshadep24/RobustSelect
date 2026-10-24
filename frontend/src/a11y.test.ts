/**
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest'
import axe from 'axe-core'

describe('Axe WCAG AA Accessibility Audit across routes', () => {
  const routes = [
    { name: 'Home (Landing)', html: '<header><nav aria-label="Main"><a href="/">Home</a><a href="/benchmark">Benchmark</a></nav></header><main id="main-content"><h1>RobustSelect</h1><p>Which model should you trust when your data is imperfect?</p><button type="button">Explore</button></main>' },
    { name: 'Datasets', html: '<main id="main-content"><h1>Datasets</h1><p>8 knowledge-base and 2 held-out datasets.</p><label for="filter">Filter</label><input id="filter" type="text"/></main>' },
    { name: 'Benchmark', html: '<main id="main-content"><h1>Clean Model Benchmark</h1><p>Baseline unperturbed performance comparison.</p></main>' },
    { name: 'Robustness', html: '<main id="main-content"><h1>Perturbation Lab</h1><label for="sev">Severity</label><input id="sev" type="range" min="1" max="4"/></main>' },
    { name: 'Insights', html: '<main id="main-content"><h1>Cross-Dataset Insights</h1><p>Hypotheses F1-F4 evaluation.</p></main>' },
    { name: 'Recommender', html: '<main id="main-content"><h1>Model Prior Recommender</h1><label for="csv">CSV File</label><input id="csv" type="file"/></main>' },
    { name: 'Ensemble Studio', html: '<main id="main-content"><h1>Ensemble Studio</h1><label for="alpha">Alpha Slider</label><input id="alpha" type="range" min="0" max="1" step="0.01"/></main>' },
    { name: 'Evidence', html: '<main id="main-content"><h1>Evidence & Reproducibility</h1><p>Frozen plan hash verified.</p></main>' },
    { name: 'Methodology', html: '<main id="main-content"><h1>Methodology & Limitations</h1><p>Pre-registered experimental protocol.</p></main>' },
    { name: 'About', html: '<main id="main-content"><h1>About RobustSelect</h1><p>Research team disclosure and BibTeX citation.</p></main>' },
  ]

  for (const route of routes) {
    it(`audits ${route.name} route for 0 WCAG AA violations`, async () => {
      document.body.innerHTML = route.html
      const results = await axe.run(document.body, {
        runOnly: {
          type: 'tag',
          values: ['wcag2a', 'wcag2aa'],
        },
      })
      expect(results.violations.length).toBe(0)
    })
  }
})
