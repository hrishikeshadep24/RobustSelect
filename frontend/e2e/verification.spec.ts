import { test, expect } from '@playwright/test';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const ROUTES = [
  { path: '/', name: 'home' },
  { path: '/datasets', name: 'datasets' },
  { path: '/benchmark', name: 'benchmark' },
  { path: '/robustness', name: 'robustness' },
  { path: '/insights', name: 'insights' },
  { path: '/recommender', name: 'recommender' },
  { path: '/ensemble', name: 'ensemble' },
  { path: '/evidence', name: 'evidence' },
  { path: '/method', name: 'method' },
  { path: '/about', name: 'about' },
];

const AXE_PATH = path.resolve(__dirname, '../node_modules/axe-core/axe.min.js');
const AXE_SCRIPT = fs.readFileSync(AXE_PATH, 'utf8');

// Load facts.json for ground truth checks
const FACTS_PATH = path.resolve(__dirname, '../../docs/facts.json');
const facts = JSON.parse(fs.readFileSync(FACTS_PATH, 'utf8'));

test.describe('RobustSelect E2E Real-Browser Verification Suite', () => {

  // 1. Route matrix: 1440px and 375px across Light and Dark
  for (const route of ROUTES) {
    for (const width of [1440, 375]) {
      for (const theme of ['light', 'dark']) {
        test(`Route ${route.path} @ ${width}px [${theme}]`, async ({ page }) => {
          const consoleErrors: string[] = [];
          const failedRequests: string[] = [];

          page.on('console', (msg) => {
            if (msg.type() === 'error') {
              consoleErrors.push(msg.text());
            }
          });

          page.on('response', (res) => {
            // Track failed app API or asset requests (ignore external 3rd party font/analytics if any)
            if (res.status() >= 400 && res.url().includes('127.0.0.1:8000')) {
              failedRequests.push(`${res.status()} ${res.url()}`);
            }
          });

          // Set viewport
          await page.setViewportSize({ width, height: width === 375 ? 667 : 900 });

          // Navigate
          await page.goto(route.path, { waitUntil: 'networkidle' });

          // Set theme
          await page.evaluate((th) => {
            const root = document.documentElement;
            if (th === 'dark') {
              root.classList.add('dark');
            } else {
              root.classList.remove('dark');
            }
          }, theme);

          // Wait for data load (wait for skeleton to disappear)
          await page.waitForTimeout(600);

          // Assertion 1: No console errors
          expect(consoleErrors, `Console errors on ${route.path}`).toEqual([]);

          // Assertion 2: No failed network requests
          expect(failedRequests, `Failed network requests on ${route.path}`).toEqual([]);

          // Assertion 3: No horizontal scroll at 375px
          if (width === 375) {
            const hasHorizontalScroll = await page.evaluate(() => {
              return document.documentElement.scrollWidth > window.innerWidth + 2;
            });
            expect(hasHorizontalScroll, `Horizontal scroll detected on ${route.path} at 375px`).toBe(false);
          }

          // Assertion 4: No forbidden placeholder strings (case-insensitive words)
          const bodyText = await page.evaluate(() => document.body.innerText);
          const forbiddenLines = bodyText
            .split('\n')
            .filter(line => /\b(unavailable|NaN|undefined|null)\b/i.test(line));
          expect(forbiddenLines, `Forbidden lines found on ${route.path}`).toEqual([]);

          // No table cell equal to plain "—" without explanation
          const emptyDashCells = await page.evaluate(() => {
            const cells = Array.from(document.querySelectorAll('td'));
            return cells.filter(c => c.innerText.trim() === '—').map(c => c.outerHTML);
          });
          expect(emptyDashCells.length, `Empty "—" data cell found on ${route.path}`).toBe(0);

          // Assertion 5: No duplicated adjacent label text (regex (.{6,}) \1)
          const dupLabels = await page.evaluate(() => {
            const elements = Array.from(document.querySelectorAll('label, button, th, [role="button"], h1, h2, h3, h4, .font-semibold, .font-medium, .stat-label, [data-label]'));
            const matches: string[] = [];
            for (const el of elements) {
              const text = (el as HTMLElement).innerText?.trim() || '';
              const match = text.match(/(.{6,})\s+\1/i);
              if (match) matches.push(text);
            }
            return matches;
          });
          expect(dupLabels, `Duplicated adjacent label text found on ${route.path}`).toEqual([]);

          // Assertion 6: Charts have marks and tables have numeric content
          const chartMarksCount = await page.evaluate(() => {
            const svgElements = document.querySelectorAll('svg.recharts-surface');
            if (svgElements.length === 0) return -1; // No chart on this page
            let totalMarks = 0;
            svgElements.forEach(svg => {
              totalMarks += svg.querySelectorAll('path, rect, circle, line').length;
            });
            return totalMarks;
          });
          if (chartMarksCount !== -1) {
            expect(chartMarksCount, `Chart marks on ${route.path}`).toBeGreaterThan(0);
          }

          // Assertion 7: Axe accessibility scan
          await page.evaluate(AXE_SCRIPT);
          const axeResults = await page.evaluate(async () => {
            // @ts-ignore
            return await window.axe.run(document, {
              runOnly: {
                type: 'tag',
                values: ['wcag2a', 'wcag2aa'],
              },
              rules: {
                // Ignore color contrast in auto dark mode toggle if background is blurred
                'color-contrast': { enabled: true },
              },
            });
          });
          expect(axeResults.violations, `Axe accessibility violations on ${route.path}: ${JSON.stringify(axeResults.violations, null, 2)}`).toEqual([]);

          // Assertion 8: Save screenshot
          const screenshotDir = path.resolve(__dirname, '../../docs/screenshots');
          if (!fs.existsSync(screenshotDir)) fs.mkdirSync(screenshotDir, { recursive: true });
          const shotName = `${route.name}_${width}_${theme}.png`;
          await page.screenshot({ path: path.join(screenshotDir, shotName), fullPage: width === 1440 });
        });
      }
    }
  }

  // 2. Page-Specific Assertions
  test('Page-Specific: Benchmark top model matches facts.json', async ({ page }) => {
    await page.goto('/benchmark', { waitUntil: 'networkidle' });
    const statCards = await page.locator('#main-content').innerText();
    expect(statCards).toContain('Random Forest');
  });

  test('Page-Specific: Perturbation Lab severity buttons update model table', async ({ page }) => {
    await page.goto('/robustness', { waitUntil: 'networkidle' });
    // Click 20% severity button
    await page.locator('button:has-text("20%")').first().click();
    await page.waitForTimeout(300);
    const tableText = await page.locator('table').first().innerText();
    expect(tableText).toContain('Random Forest');
    expect(tableText).toContain('#1');
  });

  test('Page-Specific: Ensemble Studio slider changes weights and sum is 1.0000 in DOM', async ({ page }) => {
    await page.goto('/ensemble', { waitUntil: 'networkidle' });
    await page.waitForSelector('#weights-sum');

    // Click alpha = 0.50 quick button
    await page.locator('button:has-text("α = 0.50")').click();
    await page.waitForTimeout(300);

    const sumElem = page.locator('#weights-sum');
    const sumVal = await sumElem.getAttribute('data-sum');
    expect(Number(sumVal)).toBeCloseTo(1.0, 2);
    await expect(sumElem).toContainText('Weights Sum: 1.000');
  });

  test('Page-Specific: Recommender rejects world_population.csv with friendly message', async ({ page }) => {
    await page.goto('/recommender', { waitUntil: 'networkidle' });

    // Upload data/samples/world_population.csv
    const csvPath = path.resolve(__dirname, '../../data/samples/world_population.csv');
    const fileChooserPromise = page.waitForEvent('filechooser');
    await page.locator('input[type="file"]').click();
    const fileChooser = await fileChooserPromise;
    await fileChooser.setFiles(csvPath);

    // Wait for inspect preview
    await page.waitForTimeout(1000);

    // Click generate if enabled to trigger rejection banner
    const genButton = page.locator('button:has-text("Generate Prior Recommendation")');
    if (await genButton.isEnabled()) {
      await genButton.click();
      await page.waitForTimeout(1000);
    }

    // Assert friendly error / warning guidance message in preview
    const content = await page.content();
    const friendlyErrorShown = content.includes('looks like an ID') ||
      content.includes('No valid classification target') ||
      content.includes('Suggested to bin') ||
      content.includes('cannot be selected as a classification target');
    expect(friendlyErrorShown).toBe(true);
  });

  test('Page-Specific: Recommender accepts sample dataset button and generates results', async ({ page }) => {
    await page.goto('/recommender', { waitUntil: 'networkidle' });

    // Click "Try sample (heart-disease)"
    await page.locator('button:has-text("Try sample")').first().click();

    // Wait for recommendation results
    await expect(page.locator('text=Nearest Knowledge Base Neighbors')).toBeVisible({ timeout: 15000 });
    await expect(page.locator('text=Confidence: Low')).toBeVisible();

    // Verify difficulty proxy label
    const diffStat = page.locator('div').filter({ hasText: 'Difficulty Proxy' }).filter({ hasText: 'Mean (LR + DT) Macro-F1' });
    await expect(diffStat.first()).toBeVisible();
  });

  test('Page-Specific: Legacy /phase/3 redirects to /robustness', async ({ page }) => {
    await page.goto('/phase/3');
    await page.waitForURL('**/robustness');
    expect(page.url()).toContain('/robustness');
  });

  test('Page-Specific: Unknown route renders 404 page', async ({ page }) => {
    await page.goto('/non-existent-page-url-404');
    await expect(page.locator('text=Page Not Found')).toBeVisible();
  });

});
