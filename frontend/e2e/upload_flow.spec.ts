import { test, expect } from '@playwright/test';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const AXE_PATH = path.resolve(__dirname, '../node_modules/axe-core/axe.min.js');
const AXE_SCRIPT = fs.readFileSync(AXE_PATH, 'utf8');

const FACTS_PATH = path.resolve(__dirname, '../../docs/facts.json');
const facts = JSON.parse(fs.readFileSync(FACTS_PATH, 'utf8'));

test.describe('Upload Flow, My Datasets Layer & Holdout/LODO Verification', () => {

  // Test 1: world_population.csv gives friendly error and ID rejection
  test('1. world_population.csv gives friendly error and ID rejection', async ({ page }) => {
    await page.goto('/recommender', { waitUntil: 'networkidle' });

    const csvPath = path.resolve(__dirname, '../../scratch/world_population.csv');
    const fileChooserPromise = page.waitForEvent('filechooser');
    await page.locator('input[type="file"]').click();
    const fileChooser = await fileChooserPromise;
    await fileChooser.setFiles(csvPath);

    // Wait for inspect preview
    await page.waitForTimeout(1000);

    // Assert that Country/Territory is either disabled / marked "looks like an ID" or friendly message is shown
    const content = await page.content();
    const idRejected = content.includes('looks like an ID') || content.includes('No valid classification target') || content.includes('exceeding valid range');
    expect(idRejected).toBe(true);
  });

  // Test 2: Upload valid CSV -> appears in My Datasets, Datasets tab, Lab & Ensemble
  test('2. Upload valid CSV -> appears in My Datasets, Datasets tab, Lab & Ensemble', async ({ page }) => {
    await page.goto('/recommender', { waitUntil: 'networkidle' });

    // Upload scratch/valid_sample.csv (120 rows)
    const validCsvPath = path.resolve(__dirname, '../../scratch/valid_sample.csv');
    const fileChooserPromise = page.waitForEvent('filechooser');
    await page.locator('input[type="file"]').click();
    const fileChooser = await fileChooserPromise;
    await fileChooser.setFiles(validCsvPath);

    // Target "target" should be auto-detected
    await page.waitForTimeout(1000);

    // Click Generate Prior Recommendation
    const genButton = page.locator('button:has-text("Generate Prior Recommendation")');
    await expect(genButton).toBeEnabled();
    await genButton.click();

    // Verify recommendations render
    await expect(page.locator('text=Nearest Knowledge Base Neighbors')).toBeVisible({ timeout: 15000 });

    // TopBar header badge "My datasets" should be visible
    const badge = page.locator('header button:has-text("My datasets")');
    await expect(badge).toBeVisible();

    // Verify Datasets Page "My datasets" tab
    await page.goto('/datasets', { waitUntil: 'networkidle' });
    const myDsTab = page.locator('#main-content button:has-text("My datasets")');
    await expect(myDsTab).toBeVisible();
    await myDsTab.click();
    await expect(page.locator('text=Uploaded (not in knowledge base)').first()).toBeVisible();

    // Verify Perturbation Lab dataset dropdown has My Datasets group
    await page.goto('/robustness', { waitUntil: 'networkidle' });
    const dsSelect = page.locator('select[aria-label="Dataset"]');
    await expect(dsSelect).toBeVisible();
    const labOptions = await dsSelect.locator('optgroup[label="My datasets"]').count();
    expect(labOptions).toBeGreaterThanOrEqual(1);

    // Select the uploaded dataset in Lab
    const labVal = await dsSelect.locator('optgroup[label="My datasets"] option').first().getAttribute('value');
    if (labVal) {
      await dsSelect.selectOption(labVal);
    }

    // Verify "Run robustness test on this dataset" button or runner
    const runBtn = page.locator('button:has-text("Run robustness test on this dataset")');
    if (await runBtn.isVisible()) {
      await runBtn.click();
      // Wait for test to complete (120 rows completes quickly < 5s)
      await expect(page.locator('text=uploaded, 1 seed, not part of the study').first()).toBeVisible({ timeout: 15000 });
    }

    // Verify Ensemble Studio dataset dropdown has My Datasets
    await page.goto('/ensemble', { waitUntil: 'networkidle' });
    const ensSelect = page.locator('select[aria-label="Dataset"]');
    await expect(ensSelect).toBeVisible();
    const ensOptions = await ensSelect.locator('optgroup[label="My datasets"]').count();
    expect(ensOptions).toBeGreaterThanOrEqual(1);

    // Select user dataset in Ensemble Studio
    const ensVal = await ensSelect.locator('optgroup[label="My datasets"] option').first().getAttribute('value');
    if (ensVal) {
      await ensSelect.selectOption(ensVal);
    }
    await expect(page.locator('text=your data').first()).toBeVisible();

    // Verify Clean Benchmark optional "Add my dataset to this table"
    await page.goto('/benchmark', { waitUntil: 'networkidle' });
    const checkbox = page.locator('input[type="checkbox"]');
    if (await checkbox.isVisible()) {
      await checkbox.check();
      await expect(page.locator('text=your data · isolated')).toBeVisible();
    }
  });

  // Test 3: Main-page headline numbers remain unchanged
  test('3. Main-page headline numbers remain identical to facts.json', async ({ page }) => {
    await page.goto('/', { waitUntil: 'networkidle' });

    // Verify KPI numbers from facts.json
    await expect(page.locator(`text=${facts.datasets.n_knowledge_base}`).first()).toBeVisible();
    await expect(page.locator(`text=${facts.models.length}`).first()).toBeVisible();
    await expect(page.locator(`text=${facts.perturbations.length}`).first()).toBeVisible();
    await expect(page.locator('text=660').first()).toBeVisible();
  });

  // Test 4: Holdouts (Adult & Letter) and Nested LODO show real numbers and no N/A
  test('4. Recommender Holdouts & LODO render real numbers without N/A', async ({ page }) => {
    await page.goto('/recommender', { waitUntil: 'networkidle' });

    // Switch to Pre-computed Holdouts tab
    const holdoutsTab = page.locator('button:has-text("Pre-computed Holdouts")');
    await expect(holdoutsTab).toBeVisible();
    await holdoutsTab.click();

    // Verify Adult and Letter holdout cards
    await expect(page.locator('text=Strictly Isolated Test Holdouts: Adult & Letter')).toBeVisible();
    await expect(page.locator('text=adult').first()).toBeVisible();
    await expect(page.locator('text=letter').first()).toBeVisible();

    // Verify 3 nearest neighbours with distance and weight %
    await expect(page.locator('text=churn').first()).toBeVisible();
    await expect(page.locator('text=banknote').first()).toBeVisible();

    // Switch to Nested LODO tab
    const lodoTab = page.locator('button:has-text("Nested LODO Protocol & Verdict")');
    await expect(lodoTab).toBeVisible();
    await lodoTab.click();

    // Verify LODO outer folds table columns
    await expect(page.locator('th:has-text("Held-out Dataset")')).toBeVisible();
    await expect(page.locator('th:has-text("Winner")')).toBeVisible();

    // Verify overall comparison table
    await expect(page.locator('text=Random Guessing').first()).toBeVisible();
    await expect(page.locator('text=P_global (Dataset-Agnostic Baseline)').first()).toBeVisible();
    await expect(page.locator('text=P_sim (k=3 Similarity-Weighted)').first()).toBeVisible();
    await expect(page.locator('text=P_blend (Nested LODO').first()).toBeVisible();
    await expect(page.locator('text=Oracle Upper Bound').first()).toBeVisible();

    // Verify verdict text comes from file
    await expect(page.locator('text=No evidence that similarity improves on a global prior')).toBeVisible();

    // Verify Phase 6 sentence "W = 5.0, Holm 0.328" is NOT present on this tab
    const lodoContent = await page.content();
    expect(lodoContent.includes('W = 5.0, Holm 0.328')).toBe(false);
  });

  // Test 5: Evidence page renders deviations directly from file
  test('5. Evidence page renders deviations list (a)-(k) without speculative causes', async ({ page }) => {
    await page.goto('/evidence', { waitUntil: 'networkidle' });

    // Verify deviations list heading and items
    await expect(page.locator('text=Audit Log & Recorded Deviations (a – k)')).toBeVisible();
    await expect(page.locator('strong:has-text("(a)")')).toBeVisible();
    await expect(page.locator('strong:has-text("(j)")')).toBeVisible();

    // Verify sonar limitation stated strictly without causes
    const evidenceContent = await page.content();
    expect(evidenceContent.includes('21 of 75 conditions have calibrated F1 below half of the hard-label F1')).toBe(true);
    expect(evidenceContent.includes('due to small sample size')).toBe(false);
  });

  // Test 6: Axe WCAG AA audit on changed routes (0 violations)
  for (const route of ['/recommender', '/datasets', '/robustness', '/ensemble', '/benchmark', '/evidence']) {
    test(`6. Axe WCAG AA audit: ${route} has 0 violations`, async ({ page }) => {
      await page.setViewportSize({ width: 1440, height: 900 });
      await page.goto(route, { waitUntil: 'networkidle' });

      // Inject axe-core
      await page.evaluate(AXE_SCRIPT);

      // Run axe evaluation
      const results: any = await page.evaluate(async () => {
        // @ts-ignore
        return await window.axe.run(document, {
          runOnly: {
            type: 'tag',
            values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'],
          },
          rules: {
            'color-contrast': { enabled: true },
          },
        });
      });

      const violations = results.violations || [];
      if (violations.length > 0) {
        console.error(`Axe violations on ${route}:`, JSON.stringify(violations, null, 2));
      }
      expect(violations.length).toBe(0);
    });
  }
});
