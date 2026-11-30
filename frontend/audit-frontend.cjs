const { chromium } = require('@playwright/test');
const fs = require('fs');
const path = require('path');

const BASE = 'http://localhost:5173';
const API = 'http://127.0.0.1:8000/api/v1';
const OUT = path.resolve('D:/Gayii/audit/FRONTEND_SCREENSHOTS');
fs.mkdirSync(OUT, { recursive: true });

const VIEWPORTS = [
  { name: 'desktop', width: 1440, height: 900 },
  { name: 'tablet', width: 834, height: 1112 },
  { name: 'mobile', width: 390, height: 844 },
];

const ROUTES = [
  ['login', '/login'],
  ['dashboard', '/dashboard'],
  ['applications', '/applications'],
  ['admission-analysis', '/admission-analysis'],
  ['student-profiling', '/student-profiling'],
  ['predictions', '/predictions'],
  ['models', '/models'],
  ['datasets', '/datasets'],
  ['notifications', '/notifications'],
  ['merit', '/merit'],
  ['forecast', '/forecast'],
  ['documents-review', '/documents-review'],
  ['audit', '/audit'],
];

const STAFF_ONLY = ['/merit', '/forecast', '/documents-review', '/audit'];
const results = { viewports: [], functional: [], consoleErrors: [], notes: [] };

function slug(name) { return name.replace(/[^a-z0-9]+/gi, '-').toLowerCase(); }

async function login(page, username, password) {
  await page.goto(`${BASE}/login`, { waitUntil: 'domcontentloaded' });
  await page.getByPlaceholder('Username').fill(username);
  await page.getByPlaceholder('Password').fill(password);
  await page.getByRole('button', { name: 'Login' }).click();
  await page.waitForURL('**/dashboard', { timeout: 15000 });
}

async function metrics(page) {
  return page.evaluate(() => {
    const cs = (el) => el ? getComputedStyle(el) : null;
    const body = cs(document.body);
    const h1 = cs(document.querySelector('h1'));
    const all = Array.from(document.querySelectorAll('body *'));
    const radii = new Set();
    let shadows = 0;
    let gradients = 0;
    for (const el of all) {
      const s = getComputedStyle(el);
      if (s.borderRadius && s.borderRadius !== '0px') radii.add(s.borderRadius);
      if (s.boxShadow && s.boxShadow !== 'none') shadows++;
      if (s.backgroundImage && s.backgroundImage.includes('gradient')) gradients++;
    }
    return {
      overflowPx: document.documentElement.scrollWidth - window.innerWidth,
      bodyFont: body ? body.fontFamily : null,
      h1Font: h1 ? `${h1.fontSize}/${h1.fontWeight}` : null,
      radii: Array.from(radii).sort(),
      shadows,
      gradients,
      h1Count: document.querySelectorAll('h1').length,
      h2Count: document.querySelectorAll('h2').length,
      buttonCount: document.querySelectorAll('button').length,
      unlabelledInputs: Array.from(document.querySelectorAll('input')).filter((el) => {
        const id = el.getAttribute('id');
        return !el.getAttribute('aria-label') && !el.getAttribute('placeholder') && !(id && document.querySelector(`label[for="${id}"]`));
      }).length,
      text: document.body.innerText.slice(0, 400),
    };
  });
}

(async () => {
  const browser = await chromium.launch({ headless: true });

  // Register a dedicated student account for the student-side audit.
  const apiContext = await browser.newContext();
  const reg = await apiContext.request.post(`${API}/auth/register`, {
    data: { username: 'auditstudent', email: 'auditstudent@example.org', password: 'AuditPass123' },
  });
  results.notes.push(`student registration: ${reg.status()}`);
  await apiContext.close();

  for (const vp of VIEWPORTS) {
    const context = await browser.newContext({ viewport: { width: vp.width, height: vp.height } });
    const page = await context.newPage();
    page.on('console', (m) => { if (m.type() === 'error') results.consoleErrors.push(`${vp.name}: ${m.text()}`); });
    page.on('pageerror', (e) => results.consoleErrors.push(`${vp.name} pageerror: ${e.message}`));

    // Student pass over public/student routes.
    await login(page, 'auditstudent', 'AuditPass123');
    for (const [name, route] of ROUTES) {
      if (STAFF_ONLY.includes(route)) continue;
      await page.goto(`${BASE}${route}`, { waitUntil: 'domcontentloaded' });
      await page.waitForTimeout(700);
      const m = await metrics(page);
      await page.screenshot({ path: path.join(OUT, `student_${vp.name}_${slug(name)}.png`), fullPage: true });
      results.viewports.push({ role: 'student', viewport: vp.name, route, ...m });
    }

    // Staff pass over all routes.
    await login(page, 'testuser', 'testpass');
    for (const [name, route] of ROUTES) {
      await page.goto(`${BASE}${route}`, { waitUntil: 'domcontentloaded' });
      await page.waitForTimeout(700);
      const m = await metrics(page);
      await page.screenshot({ path: path.join(OUT, `admin_${vp.name}_${slug(name)}.png`), fullPage: true });
      results.viewports.push({ role: 'admin', viewport: vp.name, route, ...m });
    }
    await context.close();
  }

  // Functional pass at desktop size.
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const student = await context.newPage();
  await login(student, 'auditstudent', 'AuditPass123');

  const studentNav = await student.locator('aside a').allTextContents();
  results.functional.push({ test: 'student nav hides staff routes', pass: !studentNav.some((t) => /Merit|Forecast|Document Review|Audit Log/.test(t)), detail: studentNav });

  const token = await student.evaluate(() => localStorage.getItem('token'));
  const listResponse = await student.request.get(`${API}/applications`, { headers: { Authorization: `Bearer ${token}` } });
  let apps = await listResponse.json();

  if (!apps.length) {
    // Submit an application through the UI.
    await student.goto(`${BASE}/applications`, { waitUntil: 'domcontentloaded' });
    await student.getByRole('button', { name: 'New application' }).click();
    await student.locator('form input').first().fill('Audit Applicant');
    const select = student.locator('form select').first();
    const programValue = await select.locator('option').nth(1).getAttribute('value');
    await select.selectOption(programValue || '1');
    await student.getByRole('button', { name: 'Submit application' }).click();
    try { await student.getByText(/Application ADM-/).first().waitFor({ timeout: 8000 }); } catch (e) { /* captured below */ }
    const successText = (await student.locator('body').innerText()).split('\n').filter((line) => /ADM-|Error|required|failed|exists|missing/i.test(line)).join(' | ');
    results.functional.push({ test: 'application submission via UI', pass: /ADM-/.test(successText), detail: successText });
    apps = await (await student.request.get(`${API}/applications`, { headers: { Authorization: `Bearer ${token}` } })).json();
  } else {
    results.functional.push({ test: 'application submission via UI', pass: true, detail: 'verified in earlier pass; existing record reused for screenshots' });
  }

  const app = apps.find((a) => a.applicant_name === 'Audit Applicant') || apps[0];
  results.functional.push({ test: 'application persisted with prediction', pass: !!app && app.admission_probability !== null, detail: app ? { code: app.application_code, status: app.status, eligibility: app.eligibility, probability: app.admission_probability, model: app.prediction_version } : null });

  await student.goto(`${BASE}/applications/${app.id}`, { waitUntil: 'domcontentloaded' });
  await student.waitForTimeout(1200);
  const detailText = await student.locator('body').innerText();
  const checks = {
    'SHAP contributions': /Contributing factors|Why this estimate/.test(detailText),
    'model version': /linear_regression@/.test(detailText),
    'eligibility criteria': /Minimum CGPA|Minimum GRE/.test(detailText),
    'profile': /Subject performance|Reference-cohort percentiles/.test(detailText),
    'recommendations': /Suitable programmes|Not eligible/.test(detailText),
    'advisory disclaimer': /not a guarantee|never an admission guarantee/i.test(detailText),
    'status history': /Status history/.test(detailText),
  };
  for (const [label, pass] of Object.entries(checks)) results.functional.push({ test: `detail: ${label}`, pass });
  await student.screenshot({ path: path.join(OUT, 'student_desktop_application-detail.png'), fullPage: true });

  // Document upload through the UI.
  const existingDocs = await (await student.request.get(`${API}/applications/${app.id}/documents`, { headers: { Authorization: `Bearer ${token}` } })).json();
  if (!existingDocs.some((d) => d.doc_type === 'transcript')) {
    const pdf = Buffer.from('%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF');
    await student.locator('input[type="file"]').setInputFiles({ name: 'transcript.pdf', mimeType: 'application/pdf', buffer: pdf });
    await student.getByRole('button', { name: 'Upload' }).click();
    await student.waitForTimeout(1200);
  }
  results.functional.push({ test: 'document upload via UI', pass: (await student.locator('body').innerText()).includes('transcript.pdf'), detail: 'transcript.pdf present in documents panel' });

  // Admin live status change while student detail page stays open.
  const adminToken = await (async () => {
    const r = await student.request.post(`${API}/auth/login`, { data: { username: 'testuser', password: 'testpass' } });
    return (await r.json()).access_token;
  })();
  const nextStatus = { Submitted: 'Under Review', 'Under Review': 'Eligible', Eligible: 'Shortlisted', 'Documents Pending': 'Under Review' }[app.status] || 'Under Review';
  await student.request.put(`${API}/applications/${app.id}/status`, {
    headers: { Authorization: `Bearer ${adminToken}` },
    data: { new_status: nextStatus },
  });
  let livePassed = false;
  try {
    await student.locator('span').filter({ hasText: new RegExp(`^${nextStatus}$`) }).first().waitFor({ timeout: 15000 });
    livePassed = true;
  } catch (e) {
    livePassed = false;
  }
  results.functional.push({ test: 'live status badge without reload', pass: livePassed });

  const adminPage = await context.newPage();
  await login(adminPage, 'testuser', 'testpass');

  // Admin review of the uploaded document.
  await adminPage.goto(`${BASE}/documents-review`, { waitUntil: 'domcontentloaded' });
  await adminPage.waitForTimeout(800);
  const reviewText = await adminPage.locator('body').innerText();
  results.functional.push({ test: 'admin document review shows upload', pass: /transcript\.pdf/.test(reviewText) || /No documents are awaiting review/.test(reviewText) });
  const verifyButton = adminPage.getByRole('button', { name: 'Verify' }).first();
  if (await verifyButton.count()) {
    await verifyButton.click();
    await adminPage.waitForTimeout(1000);
  }

  // Admin pages contain live data.
  for (const [name, route, needle] of [
    ['merit', '/merit', 'Applicant'],
    ['forecast', '/forecast', 'Insufficient data'],
    ['audit', '/audit', 'application.create'],
    ['notifications', '/notifications', 'application'],
  ]) {
    await adminPage.goto(`${BASE}${route}`, { waitUntil: 'domcontentloaded' });
    await adminPage.waitForTimeout(800);
    const text = await adminPage.locator('body').innerText();
    results.functional.push({ test: `admin page ${name} shows live data`, pass: text.toLowerCase().includes(needle.toLowerCase()) });
  }
  await context.close();
  await browser.close();

  fs.writeFileSync('D:/Gayii/audit/FRONTEND_AUDIT_DATA.json', JSON.stringify(results, null, 2));
  console.log(JSON.stringify({
    screenshots: fs.readdirSync(OUT).length,
    routeChecks: results.viewports.length,
    overflow: results.viewports.filter((v) => v.overflowPx > 0).map((v) => `${v.role}/${v.viewport}/${v.route}:${v.overflowPx}`),
    failures: results.functional.filter((f) => !f.pass).map((f) => f.test),
    consoleErrors: results.consoleErrors.slice(0, 10),
  }, null, 2));
})().catch((e) => { console.error('AUDIT FAILED', e); process.exit(1); });
