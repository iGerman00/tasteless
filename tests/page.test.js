// Opens docs/index.html in a real browser and checks the layout, the controls and the slop score.
// Uses only the two parodies on the page, so no real lyrics are needed.
const assert = require('node:assert');
const path = require('node:path');
const { chromium } = require('playwright');

const url = 'file://' + path.join(__dirname, '../docs/index.html');

const disguises = {
  'lookalike letters': t => t.replace(/o/g, 'о').replace(/e/g, 'е'),
  leetspeak: t => t.replace(/o/g, '0').replace(/e/g, '3').replace(/i/g, '1'),
  misspellings: t => t.replace(/whispers/gi, 'whipsers').replace(/shadows/gi, 'shadwos').replace(/neon/gi, 'n e o n').replace(/dreams/gi, 'dreeeams'),
  'invisible characters': t => t.replace(/([a-z])([a-z])/g, '$1\u200b$2'),
  capitals: t => t.toUpperCase(),
  hyphens: t => t.replace(/([a-z]{2})([a-z]{3})/g, '$1-$2'),
  repeats: t => (t + '\n\n').repeat(5),
  'one long line': t => t.replace(/\n+/g, ' '),
};
const refused = {
  'too short': 'hello there my friend',
  'word salad': 'shadow whisper neon echo '.repeat(30) + 'moonlight velvet static glow ember '.repeat(9),
  French: 'je ne sais pas pourquoi tu es parti sans moi et la nuit est belle comme un reve '.repeat(6),
};

(async () => {
  const browser = await chromium.launch();
  const errors = [];
  for (const [width, colorScheme] of [[1200, 'light'], [390, 'dark']]) {
    const page = await browser.newPage({ viewport: { width, height: 900 }, colorScheme });
    page.on('pageerror', e => errors.push(e.message));
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(300);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width, 'page scrolls sideways');

    const score = text => page.evaluate(t => window.__check(t)[1], text);
    await page.click('#s24');
    const classic = await page.inputValue('#ly');
    const plain = await score(classic);
    assert(plain > 95, `the 2024 parody scored ${plain}`);
    for (const [name, change] of Object.entries(disguises)) {
      const s = await score(change(classic));
      assert(s > 95, `${name} brought the score down to ${s}`);
    }
    for (const [name, text] of Object.entries(refused)) assert.equal(await score(text), null, `${name} got a score`);

    await page.click('#s26');
    const mark = page.locator('#marked mark').filter({ hasText: 'goes' }).first();
    await mark.hover();
    const tip = await page.locator('#mt').innerText();
    assert(tip.includes('the room goes still'), `tooltip said: ${tip}`);
    await page.locator('#marked mark').filter({ hasText: 'shoes' }).first().hover();
    assert((await page.locator('#mt > div').count()) > 1, 'overlapping reasons are not all listed');

    await page.click('#clr');
    assert.equal(await page.textContent('#vt'), 'Nothing to check yet');
    await page.fill('#q', 'whisper');
    assert.equal(await page.textContent('#wc'), '0 words');
    await page.click('#er [data-e="2024"]');
    assert.equal(await page.textContent('#wc'), '1 word');
    console.log(`${width}px ${colorScheme}: ok`);
  }
  assert.deepEqual(errors, []);
  await browser.close();
})().catch(e => {
  console.error(e);
  process.exit(1);
});
