// Exercise the real panel with simulated HA state; never connect to a lamp.
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
(async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({ locale: 'de-DE' });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.route('http://studio.test/**', route => route.fulfill({
      contentType: 'text/html; charset=utf-8', body: '<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><body style="margin:0"><script>' +
        fs.readFileSync(path.join(root, 'custom_components/aipai_light/panel/reef-studio.js'), 'utf8') + '</script></body>',
    }));
    await page.goto('http://studio.test/');
    await page.evaluate(() => {
      const points = [0, 480, 600, 1080, 1200].map((minute, i) => ({ minute, levels: i === 2 || i === 3 ? [25, 65, 3, 2, 80, 10, 5, 15] : Array(8).fill(0) }));
      const light = { serial: 'demo', name: 'Riffaquarium · A8SE II MAX Pro', ip_address: '192.0.2.10', labels: ['White', 'Blue', 'Red', 'Green', 'Royal Blue', 'Purple', 'UV', 'Warm White'], programs: { day: { name: 'Riff · Tageslicht', points } }, scenes: { blue: { name: 'Blaulicht', levels: [0, 40, 0, 0, 80, 15, 0, 0] } }, program: 'day', program_execution: 'device', startup_hold: false, scene: null, preview: null, firmware_points: points, local: true, online: true, minute: 780, timezone: 'Europe/Berlin', temperature: 38.5, sent: null, reported: [25, 65, 3, 2, 80, 10, 5, 15], activity: [] };
      const panel = document.createElement('aipai-reef-studio');
      const six = {...light,serial:'six',name:'A7 SIII',labels:light.labels.slice(0,6)};
      panel.hass = { callWS: async () => ({ lights: [light,six], groups: [{ ...light, serial: 'group:demo', group: true, group_id: 'demo', name: 'Hauptbecken', members: ['six','demo'] }] }) };
      document.body.append(panel);
    });
    const panel = page.locator('aipai-reef-studio');
    assert((await panel.locator('#lamp option[value="demo"]').textContent()).includes('192.0.2.10'));
    assert((await panel.locator('#online').textContent()).includes('192.0.2.10'));
    await panel.locator('#library').selectOption('day');
    assert.equal(await panel.locator('#activate').textContent(), 'Auf Lampe speichern & aktivieren');
    assert((await panel.locator('#active-mode').textContent()).startsWith('Auf Lampe gespeichert'));
    await panel.locator('[data-point="2"]').click();
    const originalPoints = await panel.evaluate(el => structuredClone(el.draft.points));
    await panel.locator('#master-value').fill('50');
    const scaledPoints = await panel.evaluate(el => structuredClone(el.draft.points));
    assert.deepEqual(scaledPoints.map(point => point.levels), originalPoints.map(point =>
      point.levels.map(level => Math.round(level * 0.5))), 'Master intensity must scale every point');
    await panel.locator('[data-point="1"]').click();
    assert.equal(await panel.locator('#master-value').inputValue(), '50', 'Master intensity must survive point changes');
    await panel.locator('[data-point="2"]').click();
    const selectedBeforeDuplicate = await panel.evaluate(el => structuredClone(el.draft.points[el.point]));
    await panel.locator('#duplicate-point').click();
    const duplicateResult = await panel.evaluate(el => ({ count: el.draft.points.length, point: structuredClone(el.draft.points[el.point]) }));
    assert.equal(duplicateResult.count, originalPoints.length + 1);
    assert.deepEqual(duplicateResult.point.levels, selectedBeforeDuplicate.levels, 'Duplicated point must keep its spectrum');
    assert.notEqual(duplicateResult.point.minute, selectedBeforeDuplicate.minute, 'Duplicated point needs a free time');
    const screenshotDir = process.env.STUDIO_SCREENSHOT_DIR || '/tmp/reef-studio-design';
    fs.mkdirSync(screenshotDir, { recursive: true });
    for (const width of [1440, 1024, 768, 390, 320]) {
      await page.setViewportSize({ width, height: 1000 });
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `Page overflow at ${width}`);
      const overflows = await panel.evaluate(el => [...el.shadowRoot.querySelectorAll('button,input,select,.panel,.slider')].filter(n => n.getBoundingClientRect().right > innerWidth + 1 || n.getBoundingClientRect().left < -1).map(n => n.id || n.className));
      assert.deepEqual(overflows, [], `Controls overflow at ${width}`);
      if (width === 1440 || width === 390) await page.screenshot({ path: path.join(screenshotDir, `program-${width}.png`), fullPage: true });
      await panel.locator('details').filter({ has: page.locator('#ramp') }).evaluate(el => { el.open = true; });
      assert(await panel.locator('#ramp').isVisible());
      assert(await panel.locator('#rise').evaluate(el => el.getBoundingClientRect().right <= innerWidth), `Ramp overflow at ${width}`);
      await panel.locator('details').filter({ has: page.locator('#ramp') }).evaluate(el => { el.open = false; });
    }
    await page.setViewportSize({ width: 1440, height: 1000 });
    await panel.locator('[data-tab=scenes]').click();
    await panel.locator('#library').selectOption('blue');
    await page.screenshot({ path: path.join(screenshotDir, 'scenes.png'), fullPage: true });
    await panel.locator('#copy').click();
    assert(await panel.locator('#save').isVisible());
    await panel.locator('#lamp').selectOption('group:demo');
    await panel.locator('#new').click();
    assert.equal(await panel.locator('[data-level][type=range]').count(), 8);
    await panel.locator('[data-tab=groups]').click();
    await panel.locator('#new-group').click();
    assert.equal(await panel.locator('.group-member').count(), 2);
    assert(await panel.locator('.group-member').first().isVisible());
    await page.screenshot({ path: path.join(screenshotDir, 'groups.png'), fullPage: true });
    await page.setViewportSize({ width: 320, height: 900 });
    assert(await panel.locator('#save-group').evaluate(el => el.getBoundingClientRect().right <= innerWidth));
    await panel.evaluate(el => {
      el.indicatorCalls = [];
      el._hass.callWS = async msg => {el.indicatorCalls.push(msg);return {lights: el.lights.filter(l => !l.group), groups: el.groups};};
    });
    await panel.locator('[data-indicator="false"]').click();
    await page.waitForFunction(()=>!document.querySelector('aipai-reef-studio').busy);
    assert(await panel.evaluate(el => el.indicatorCalls.some(msg => msg.action === 'indicator' && msg.enabled === false && msg.serial === 'group:demo' && msg.kind === 'programs')));
    await panel.locator('[data-physical-resume="true"]').click();
    await page.waitForFunction(()=>!document.querySelector('aipai-reef-studio').busy);
    assert(await panel.evaluate(el => el.indicatorCalls.some(msg => msg.action === 'physical_resume' && msg.enabled === true && msg.serial === 'group:demo')));
    assert.deepEqual(errors, []);
    await panel.locator('[data-tab=diagnostics]').click();
    const downloadPromise = page.waitForEvent('download');
    await panel.locator('#download-log').click();
    const download = await downloadPromise;
    assert(download.suggestedFilename().startsWith('aipai-studio-diagnose-'));
    const report = JSON.parse(fs.readFileSync(await download.path(), 'utf8'));
    assert.equal(report.lights.filter(light => !light.group).length, 2);
    assert(report.lights[0].programs.day.points.length > 0);
    // Hold a write open: no second action or delayed slider preview may pass.
    await panel.evaluate(el => {
      el.testResponse = {lights: el.lights.filter(l => !l.group), groups: el.groups};
      el.testWrites = 0;
      el._hass.callWS = () => { el.testWrites++; return new Promise((resolve, reject) => { el.finishWrite = resolve; el.failWrite = reject; }); };
      el.previewLevels = [1, 2, 3, 4, 5, 6];
      el.previewTimer = setTimeout(() => el.sendLivePreview(), 30);
      el.testPending = el.send('activate', {item_id: 'day'});
      el.send('activate', {item_id: 'day'});
      el.group('group_save', {});
    });
    assert(await panel.locator('#transfer-overlay').isVisible());
    assert(await panel.locator('main').evaluate(el => el.inert && el.getAttribute('aria-busy') === 'true'));
    await panel.evaluate(el => el.render());
    assert(await panel.locator('#transfer-overlay').isVisible(), 'Render must preserve the transfer lock');
    await page.waitForTimeout(80);
    assert.equal(await panel.evaluate(el => el.testWrites), 1);
    await panel.evaluate(async el => { el.finishWrite(el.testResponse); await el.testPending; });
    assert.equal(await panel.locator('#transfer-overlay').count(), 0);
    assert.equal(await panel.locator('main').evaluate(el => el.inert), false);
    await panel.evaluate(el => { el.testPending = el.send('activate', {item_id: 'day'}); });
    await panel.evaluate(async el => { el.failWrite(new Error('Simulierter Übertragungsfehler')); await el.testPending; });
    assert.equal(await panel.locator('#transfer-overlay').count(), 0);
    assert((await panel.locator('#notice').textContent()).includes('Simulierter Übertragungsfehler'));
    await panel.evaluate(el => {
      el.firmwareCalls = [];
      el._hass.callWS = async msg => {
        el.firmwareCalls.push(msg);
        const lights = el.lights.filter(l => !l.group).map(light => ({...light,firmware: {manufacturer_version:'20250101',latest:'20260601',available:true,install_allowed:false,notes:'<img src=x onerror=alert(1)>'}}));
        return {lights, groups: el.groups};
      };
    });
    await panel.locator('[data-tab=firmware]').click();
    assert.equal(await panel.locator('#check-lamp-updates').count(), 1);
    assert.equal(await panel.locator('[data-firmware-check]').count(), 0);
    assert.equal(await panel.locator('[data-firmware-lamp]').count(), 2);
    assert.equal(await panel.locator('[data-firmware-lamp][open]').count(), 0);
    assert.equal(await panel.locator('[data-firmware-install]:disabled').count(), 2);
    await panel.locator('[data-firmware-lamp="six"] summary').click();
    await page.waitForFunction(()=>document.querySelector('aipai-reef-studio').firmwareExpanded.has('six'));
    await panel.locator('#check-lamp-updates').click();
    await page.waitForFunction(()=>!document.querySelector('aipai-reef-studio').busy);
    assert.equal(await panel.evaluate(el => el.firmwareCalls.filter(msg => msg.action === 'firmware_check_all').length), 1);
    assert(await panel.locator('[data-firmware-lamp="six"]').evaluate(el => el.open));
    assert(await panel.locator('#check-lamp-updates').isEnabled());
    assert.equal(await panel.locator('#editor img').count(), 0);
    assert((await panel.locator('#editor').textContent()).includes('20260601'));
    assert((await panel.locator('#editor').textContent()).includes('kein belegter Leseweg'));
    for (const width of [1440, 768, 390, 320]) {
      await page.setViewportSize({width, height: 1000});
      assert(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth), `Firmware page overflow at ${width}`);
      if (width === 1440 || width === 390) await page.screenshot({path: path.join(screenshotDir, `firmware-${width}.png`), fullPage: true});
    }
    // Acclimation: hidden without backend support (Reef Bridge), form when
    // idle, progress and a stop button while running.
    await page.setViewportSize({width: 1440, height: 1000});
    assert.equal(await panel.locator('#acclim').count(), 0, 'No acclimation UI without backend support');
    await panel.evaluate(el => {
      el.acclimCalls = [];
      const running = {started: '2026-11-30', ends: '2026-12-14', start_pct: 80, days: 14, day: 3, percent: 84, applied_pct: 84, days_remaining: 11, cancelled: false, pending: false};
      el._hass.callWS = async msg => {
        el.acclimCalls.push(msg);
        const acclimation = msg.action === 'acclim_start' ? running : null;
        const lights = el.lights.filter(l => !l.group).map(light => ({...light, acclimation}));
        return {lights, groups: el.groups.map(group => ({...group, acclimation}))};
      };
      el.kind = 'programs';
    });
    await panel.evaluate(el => el.refresh());
    await page.waitForFunction(() => document.querySelector('aipai-reef-studio').shadowRoot.querySelector('#acclim-start'));
    await panel.locator('#lamp').selectOption('demo');
    await panel.locator('#acclim-reduce').fill('20');
    await panel.locator('#acclim-days').fill('14');
    const hint = await panel.locator('#acclim-hint').textContent();
    assert(hint.includes('Heute 80 %') && hint.includes('64 % statt 80 %'), hint);
    await panel.locator('#acclim-start').click();
    await page.waitForFunction(() => !document.querySelector('aipai-reef-studio').busy);
    const start = await panel.evaluate(el => el.acclimCalls.find(msg => msg.action === 'acclim_start'));
    assert.deepEqual([start.serial, start.reduce_pct, start.days], ['demo', 20, 14]);
    assert((await panel.locator('#acclim').textContent()).includes('Tag 3 von 14'));
    assert((await panel.locator('#active-mode').textContent()).includes('Akklimatisierung 84%'));
    assert.equal(await panel.locator('#acclim-stop').count(), 1);
    await panel.evaluate(el => { el.reset(); el.update(); });
    assert.equal(await panel.locator('#chart polyline[data-curve="acclim"]').count(), 8, 'Scaled lamp curve per channel');
    assert.equal(await panel.locator('#chart polyline[data-curve="program"]').count(), 8, 'Program curve kept as reference');
    assert.equal(await panel.locator('#chart [data-now-level]').count(), 8, 'Current lamp level marked');
    assert((await panel.locator('#acclim-legend').textContent()).includes('84 %'));
    await panel.locator('.grid > .panel').first().screenshot({path: path.join(screenshotDir, 'acclimation-chart-1440.png')});
    for (const width of [1440, 390, 320]) {
      await page.setViewportSize({width, height: 1000});
      assert(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth), `Acclimation overflow at ${width}`);
      if (width !== 320) await panel.locator('#acclim').screenshot({path: path.join(screenshotDir, `acclimation-${width}.png`)});
    }
    await panel.locator('#acclim-stop').click();
    await page.waitForFunction(() => !document.querySelector('aipai-reef-studio').busy);
    assert(await panel.evaluate(el => el.acclimCalls.some(msg => msg.action === 'acclim_stop' && msg.serial === 'demo')));
    assert.equal(await panel.locator('#acclim-start').count(), 1);
    assert.equal(await panel.locator('#chart [data-curve="acclim"]').count(), 0, 'No extra curve without acclimation');
    await page.setViewportSize({width: 1440, height: 1000});
    await panel.locator('#acclim').screenshot({path: path.join(screenshotDir, 'acclimation-form-1440.png')});
    console.log('PASS: global program intensity, point duplication, 320–1440px layout, editors, groups, no JS errors. Screenshots: ' + screenshotDir);
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exit(1); });
