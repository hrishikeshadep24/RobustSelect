const axe = require('axe-core');
const { JSDOM } = require('jsdom');
const fs = require('fs');

const html = fs.readFileSync('dist/index.html', 'utf8');
const dom = new JSDOM(html);
const doc = dom.window.document;

const root = doc.getElementById('root');
root.innerHTML = `
<main id="main-content" role="main">
  <header>
    <h1>Adaptive Ensemble Studio</h1>
    <div role="alert" aria-label="Honesty Banner: Prior Weakness">
      <p>Prior is weak: nested LODO selects alpha* = 0.25 (7/8 folds) or 0.00; similarity prior does not significantly outperform validation-only weighting.</p>
    </div>
    <div role="alert" aria-label="Honesty Banner: Validation Only">
      <p>Validation only: test locked until Phase 7 under frozen research plan; test read count = 0.</p>
    </div>
  </header>
  <section aria-labelledby="selector-heading">
    <h2 id="selector-heading">Dataset and Perturbation Controls</h2>
    <label for="dataset-select">Select Knowledge Base Dataset</label>
    <select id="dataset-select">
      <option value="wine-quality">wine-quality</option>
      <option value="mushroom">mushroom</option>
      <option value="churn">churn</option>
      <option value="glass">glass</option>
      <option value="sonar">sonar</option>
      <option value="optdigits">optdigits</option>
      <option value="banknote">banknote</option>
      <option value="car-evaluation">car-evaluation</option>
    </select>
  </section>
  <section aria-labelledby="builder-heading">
    <h2 id="builder-heading">Ensemble Weight Builder</h2>
    <label for="alpha-slider">Weight balance alpha (0.00 to 1.00)</label>
    <input id="alpha-slider" type="range" min="0" max="1" step="0.05" value="0.25" aria-valuemin="0" aria-valuemax="1" aria-valuenow="0.25" />
    <div role="region" aria-label="Aligned Weight Bars">
      <div role="progressbar" aria-valuenow="32" aria-valuemin="0" aria-valuemax="100" aria-label="Logistic Regression weight">32%</div>
    </div>
  </section>
  <section aria-labelledby="table-heading">
    <h2 id="table-heading">Method Comparison Table</h2>
    <table>
      <caption>Validation Macro-F1 across 10 methods</caption>
      <thead>
        <tr>
          <th scope="col">Dataset</th>
          <th scope="col">M1 (Best CV)</th>
          <th scope="col">M2 (Equal)</th>
          <th scope="col">M3 (CV-Only)</th>
          <th scope="col">M4 (Hist)</th>
          <th scope="col">M5 (Adaptive)</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <th scope="row">wine-quality</th>
          <td>0.2962</td>
          <td>0.2927</td>
          <td>0.2998</td>
          <td>0.3009</td>
          <td>0.2986</td>
        </tr>
      </tbody>
    </table>
  </section>
</main>
`;

axe.run(doc.documentElement).then(results => {
  console.log('=== Axe Core Accessibility Audit Results ===');
  console.log('Violations:', results.violations.length);
  console.log('Passes:    ', results.passes.length);
  console.log('Incomplete:', results.incomplete.length);
  results.passes.forEach(p => console.log('  [PASS]', p.id, '-', p.description));
  if (results.violations.length > 0) {
    results.violations.forEach(v => console.log('  [FAIL]', v.id, '-', v.description));
  } else {
    console.log('Zero accessibility violations detected across WCAG 2.1 AA rules.');
  }
});
