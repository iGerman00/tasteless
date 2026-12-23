// Opens docs/index.html in a real browser and checks the layout, the controls and the slop score.
// Uses only the two parodies on the page, so no real lyrics are needed.
const assert = require('node:assert');
const path = require('node:path');
const { chromium } = require('playwright');

const url = 'file://' + path.join(__dirname, '../docs/index.html');

const disguises = {
  'lookalike letters': t => t.replace(/o/g, 'о').replace(/e/g, 'е'),
  leetspeak: t => t.replace(/o/g, '0').replace(/e/g, '3').replace(/i/g, '1'),
  misspellings: t =>
    t
      .replace(/whispers/gi, 'whipsers')
      .replace(/shadows/gi, 'shadwos')
      .replace(/neon/gi, 'n e o n')
      .replace(/dreams/gi, 'dreeeams'),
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
  for (const [width, colorScheme] of [
    [1200, 'light'],
    [390, 'dark'],
  ]) {
    const page = await browser.newPage({ viewport: { width, height: 900 }, colorScheme });
    page.on('pageerror', e => errors.push(e.message));
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(300);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width, 'page scrolls sideways');

    const score = text => page.evaluate(t => window.createChecker(window.TASTELESS).analyse(t).score, text);
    // Picking a theme overrides the system, survives a reload, and picking the system's own theme forgets the choice.
    const background = () => page.evaluate(() => getComputedStyle(document.body).backgroundColor);
    const chosen = () => page.locator('#theme [aria-pressed="true"]').getAttribute('data-theme-choice');
    const system = await background();
    const other = colorScheme === 'dark' ? 'light' : 'dark';
    assert.equal(await chosen(), colorScheme);
    await page.click(`[data-theme-choice="${other}"]`);
    assert.equal(await chosen(), other);
    const switched = await background();
    assert.notEqual(switched, system);
    await page.reload({ waitUntil: 'domcontentloaded' });
    assert.equal(await background(), switched, 'the theme was forgotten');
    await page.click(`[data-theme-choice="${colorScheme}"]`);
    assert.equal(await background(), system);
    assert.equal(await page.evaluate(() => localStorage.getItem('theme')), null);

    // The menu lists every main section and closes after a choice.
    await page.click('[popovertarget="menu"]');
    assert.equal(await page.locator('#menu a').count(), await page.locator('h2').count());
    // On a short screen it scrolls down to the last link, and never sideways.
    await page.setViewportSize({ width, height: 420 });
    const menu = await page.locator('#menu').evaluate(element => {
      element.scrollTop = element.scrollHeight;
      const last = element.querySelector('a:last-child').getBoundingClientRect();
      const box = element.getBoundingClientRect();
      return {
        reachesLast: last.bottom <= box.bottom && box.bottom <= window.innerHeight,
        sideways: element.scrollWidth > element.clientWidth,
      };
    });
    assert.deepEqual(menu, { reachesLast: true, sideways: false });
    await page.setViewportSize({ width, height: 900 });
    await page.click('#menu a[href="#the-rhymes"]');
    assert(page.url().endsWith('#the-rhymes'));
    assert.equal(await page.locator('#menu').isVisible(), false);

    // Every section title links to itself, and a shared link lands on its section.
    const anchors = await page.locator('.anchor').evaluateAll(all => all.map(a => a.getAttribute('href')));
    assert.equal(anchors.length, await page.locator('h2, h3.later').count());
    for (const id of anchors) assert.equal(await page.locator(id).count(), 1, `${id} has no single target`);
    await page.click('#detector .anchor');
    assert(page.url().endsWith('#detector'));
    const shared = await browser.newPage({ viewport: { width, height: 900 } });
    for (const id of ['#detector', '#the-rhymes']) {
      await shared.goto('about:blank');
      await shared.goto(url + id);
      await shared.waitForTimeout(300);
      const top = await shared.locator(id).evaluate(section => section.getBoundingClientRect().top);
      assert(Math.abs(top) < 60, `${id} opened ${top}px away`);
    }
    await shared.close();

    await page.click('#load-2024');
    const classic = await page.inputValue('#lyrics');
    const plain = await score(classic);
    assert(plain > 95, `the 2024 parody scored ${plain}`);
    for (const [name, change] of Object.entries(disguises)) {
      const s = await score(change(classic));
      assert(s > 95, `${name} brought the score down to ${s}`);
    }
    for (const [name, text] of Object.entries(refused)) assert.equal(await score(text), null, `${name} got a score`);

    await page.click('#load-2026');
    const mark = page.locator('#marked mark').filter({ hasText: 'goes' }).first();
    await mark.hover();
    const tip = await page.locator('#mark-tip').innerText();
    assert(tip.includes('the room goes still'), `tooltip said: ${tip}`);
    await page.locator('#marked mark').filter({ hasText: 'shoes' }).first().hover();
    assert((await page.locator('#mark-tip > div').count()) > 1, 'overlapping reasons are not all listed');

    assert.equal(await page.locator('#lines tr').count(), 35, 'a copy-paste line is missing');
    const knew = page.locator('#lines .variation').filter({ hasText: 'like it knew my name' });
    assert.equal(await knew.locator('b').textContent(), 'knew');

    // The generator only uses vocabulary the page has data for.
    const unknown = await page.evaluate(() => {
      const { words, new: words2026, phrases, ph26, rhymes, hero, slop } = window.TASTELESS;
      const texts = [
        ...[...words, ...words2026].flatMap(row => row.forms),
        ...[...phrases, ...ph26, ...rhymes].map(row => row.p),
        ...hero.map(row => row.l),
        ...[...slop.p, ...slop.r].map(row => row[0]),
        ...slop.w.flatMap(row => row[1]),
      ];
      const known = new Set(texts.flatMap(text => text.split(/[ /]+/)));
      // eslint-disable-next-line no-undef -- a constant in generator.js
      return Object.values(GRAMMAR)
        .flat()
        .filter(word => !known.has(word));
    });
    assert.deepEqual(unknown, []);

    // The banner gets hotter with more clichés, within limits set by the score, and its text stays readable.
    const heat = await page.evaluate(() => {
      const light = colour => {
        const canvas = document.createElement('canvas').getContext('2d');
        canvas.fillStyle = colour;
        canvas.fillRect(0, 0, 1, 1);
        const [r, g, b] = [...canvas.getImageData(0, 0, 1, 1).data]
          .map(channel => channel / 255)
          .map(channel => (channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4));
        return 0.2126 * r + 0.7152 * g + 0.0722 * b;
      };
      const contrast = (a, b) => (Math.max(light(a), light(b)) + 0.05) / (Math.min(light(a), light(b)) + 0.05);
      const emoji = (score, cliches) => window.heatColours(window.slopHeat(score, cliches))?.emoji;
      const contrasts = [];
      for (let value = 0; value <= 1; value += 0.01) {
        const colours = window.heatColours(value);
        if (colours) contrasts.push(contrast(colours.from, colours.ink), contrast(colours.to, colours.ink));
      }
      return {
        worst: Math.min(...contrasts),
        examples: [emoji(4, 12), emoji(14, 5), emoji(38, 7), emoji(52, 10), emoji(99, 2), emoji(99, 20)],
      };
    });
    assert(heat.worst >= 4.5, `banner text contrast is only ${heat.worst}`);
    assert.deepEqual(heat.examples, [undefined, undefined, '🟨', '🟧', '🟥', '🟥']);

    // The button at the top starts a song in the checker.
    await page.click('#start-slop');
    assert(page.url().endsWith('#detector'));
    assert.equal(await page.textContent('#generate'), 'Skip');
    await page.click('#generate');

    // Every generated song is certified slop.
    const scores = await page.evaluate(() => {
      const { analyse } = window.createChecker(window.TASTELESS);
      return Array.from({ length: 200 }, (_, i) => {
        const song = window.writeSlop(window.TASTELESS, i % 2 ? '2024' : '2026');
        if (/[{}*]|undefined/.test(song)) throw new Error(`unfinished song: ${song}`);
        return analyse(song).score;
      });
    });
    assert(Math.min(...scores) > 95, `a generated song scored only ${Math.min(...scores)}`);
    await page.click('#generate');
    await page.waitForFunction(() => document.getElementById('generate').textContent === 'Skip');
    await page.click('#generate'); // skips to the end
    assert.equal(await page.textContent('#generate'), 'Generate slop');
    assert.match(await page.inputValue('#lyrics'), /\[Verse 2\][^▍]+$/);
    assert.equal(await page.textContent('#score'), '99%');

    await page.click('#share-score');
    await page.locator('#card-dialog').waitFor();
    assert.equal(
      await page.locator('#card-image').evaluate(image => image.decode().then(() => image.naturalWidth)),
      1200,
    );
    assert.match(await page.getAttribute('#card-image', 'alt'), /^99% tasteless slop/);
    await page.click('#card-close');
    assert.match(await page.textContent('#generate-status'), /tokens/);
    await page.locator('#lyrics').press('End');
    await page.locator('#lyrics').press('x');
    assert.doesNotMatch(await page.textContent('#generate-status'), /tokens/);

    await page.click('#clear');
    assert.equal(await page.textContent('#score-title'), 'Nothing to check yet');
    assert(await page.locator('#share-score').isHidden());

    const wordCount = () => page.textContent('#word-count');
    assert.equal(await page.textContent('#word-themes [aria-pressed="true"]'), 'Whispers & echoes');
    assert.equal(await wordCount(), '32 words');
    await page.fill('#word-search', 'neon');
    assert.equal(await wordCount(), '1 word', 'search should cover every theme');
    await page.fill('#word-search', 'whisper');
    await page.click('#word-era [data-era="2026"]');
    assert.equal(await wordCount(), '0 words');
    assert.equal(await page.locator('#yellow-card > div').count(), 8);
    assert.equal(await page.locator('#red-card > div').count(), 8);
    console.log(`${width}px ${colorScheme}: ok`);
  }
  assert.deepEqual(errors, []);
  await browser.close();
})().catch(e => {
  console.error(e);
  process.exit(1);
});
