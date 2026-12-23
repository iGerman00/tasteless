// Draws the charts and lists, and runs the lyrics checker. The numbers come from data.js, the scoring from checker.js.

const data = window.TASTELESS;
const $ = id => document.getElementById(id);

const PER_PAGE = 60;
const HUMAN_SONGS = data.human_songs.toLocaleString('en');

const SAMPLE_2026 = `[Verse 1]
Your shoes by the door, your coat on the chair
Coffee in a paper cup, dust in the air
Phone face down when the room goes still
I kept your name on the windowsill

[Chorus]
Every scar became a story
Say my name slow, like it knows the way
I don't need perfect, I don't need glory
When the world gets loud I'll be here to stay`;

const SAMPLE_2024 = `[Verse]
Neon lights flicker in the midnight air
Whispers in the shadows floating everywhere
Every step a story every glance a spark
Chasing electric dreams through the dark

[Chorus]
We rise we ignite in the heart of the night
Echoes of laughter hearts burning bright
Through the chaos we find our way
Where dreams collide and shadows play`;

// Text and numbers

const escapeHtml = text =>
  String(text).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

const whole = n => Math.round(n).toLocaleString('en');

function percent(value) {
  if (value == null) return '–';
  if (value >= 10) return `${Math.round(value)}%`;
  if (value >= 0.1) return `${value.toFixed(1)}%`;
  return value === 0 ? '0%' : '<0.1%';
}

function times(ratio) {
  if (ratio >= 200) return '200×+';
  return `${ratio < 10 ? Math.round(ratio * 10) / 10 : Math.round(ratio)}×`;
}

/** Put back the capitals and apostrophes that the word lists leave out. */
const tidy = line => line.replace(/^i /, 'I ').replace(/dont/, 'don’t');

const chip = (name, ...notes) =>
  `<span>${escapeHtml(name)}${notes.map(note => `<small>${note}</small>`).join(' ')}</span>`;

const table = (headings, rows) => {
  const row = (cells, tag) => `<tr>${cells.map(cell => `<${tag}>${cell}</${tag}>`).join('')}</tr>`;
  return row(headings, 'th') + rows.map(cells => row(cells, 'td')).join('');
};

// Charts

/** Rows of [title, note, ...values], one bar per value. */
function drawBars(id, rows, colours, { max, format = percent } = {}) {
  const longest = max ?? Math.max(...rows.flatMap(([, , ...values]) => values));
  $(id).innerHTML = rows
    .map(([title, note, ...values], row) => {
      const bars = values.map((value, i) => {
        const colour = typeof colours === 'function' ? colours(row) : colours[i];
        return `<u class="${colour}" style="width:${(value / longest) * 100}%"></u><span>${format(value)}</span>`;
      });
      return `<div class="bar">
        <div><h3>${title}</h3>${note ? `<small>${note}</small>` : ''}</div>
        <div class="bar-values">${bars.join('')}</div>
      </div>`;
    })
    .join('');
}

/** Rows have a quarter `q`. Series are [key, colour, name]. A marker is { quarter, offset, label }. */
function drawLines(id, rows, series, { max, step, format, marker }) {
  const box = $(id);
  box.innerHTML = '<svg aria-hidden="true"></svg><div class="tip"></div>';
  const [svg, tip] = box.children;
  const margin = { left: 52, right: 16, top: 20, bottom: 38 };
  let width = 0;
  const xOf = i => margin.left + ((width - margin.left - margin.right) * i) / (rows.length - 1);

  const text = (x, y, content, extra = '') =>
    `<text x="${x}" y="${y}" font-size="15" fill="var(--mute)" ${extra}>${content}</text>`;

  function draw() {
    width = svg.clientWidth;
    const bottom = svg.clientHeight - margin.bottom;
    const yOf = value => margin.top + (bottom - margin.top) * (1 - value / max);
    const parts = [];

    for (let value = 0; value < max; value += step) {
      const y = yOf(value);
      parts.push(`<line x1="${margin.left}" x2="${width - margin.right}" y1="${y}" y2="${y}" stroke="var(--line)"/>`);
      parts.push(text(0, y + 5, format === percent ? `${value}%` : format(value)));
    }

    rows.forEach(({ q }, i) => {
      const roomy = width > 600 || rows.length < 16 || q[3] % 2 === 0;
      if (q.endsWith('Q1') && roomy) {
        parts.push(text(xOf(i), bottom + 28, q.slice(0, 4), `text-anchor="${i ? 'middle' : 'start'}"`));
      }
    });

    if (marker) {
      const x = xOf(rows.findIndex(row => row.q === marker.quarter) + marker.offset);
      parts.push(
        `<line x1="${x}" x2="${x}" y1="${margin.top}" y2="${bottom}" stroke="var(--ink)" stroke-dasharray="3 5"/>`,
        text(x - 10, margin.top + 12, marker.label, 'text-anchor="end" style="fill:var(--ink)"'),
      );
    }

    const labelHeights = [];
    for (const [key, colour] of series) {
      const points = rows.flatMap((row, i) => (row[key] == null ? [] : [[xOf(i), yOf(row[key])]]));
      const [endX, endY] = points.at(-1);
      const last = rows.findLast(row => row[key] != null)[key];
      let labelY = endY - 14;
      if (labelHeights.some(y => Math.abs(y - labelY) < 18)) labelY = endY + 24;
      labelHeights.push(labelY);
      parts.push(
        `<path d="M${points.join('L')}" fill="none" stroke="${colour}" stroke-width="3" stroke-linejoin="round"/>`,
        `<circle cx="${endX}" cy="${endY}" r="6" fill="${colour}" stroke="var(--bg)" stroke-width="2"/>`,
        text(width - margin.right, labelY, format(last), 'text-anchor="end" font-weight="600" style="fill:var(--ink)"'),
      );
    }
    parts.push(`<line class="cursor" y1="${margin.top}" y2="${bottom}" stroke="var(--mute)" visibility="hidden"/>`);
    svg.innerHTML = parts.join('');
  }

  new ResizeObserver(draw).observe(svg);

  box.onpointermove = event => {
    const x = event.clientX - svg.getBoundingClientRect().left;
    const spacing = (width - margin.left - margin.right) / (rows.length - 1);
    const i = Math.max(0, Math.min(rows.length - 1, Math.round((x - margin.left) / spacing)));
    const cursor = svg.querySelector('.cursor');
    cursor.setAttribute('x1', xOf(i));
    cursor.setAttribute('x2', xOf(i));
    cursor.setAttribute('visibility', 'visible');
    const values = series.map(([key, , name]) => `<br>${name}: ${rows[i][key] == null ? '–' : format(rows[i][key])}`);
    tip.innerHTML = `<b>${rows[i].q}</b>${values.join('')}`;
    tip.style.display = 'block';
    tip.style.top = '10px';
    const left = xOf(i) > width / 2 ? xOf(i) - tip.offsetWidth - 12 : xOf(i) + 12;
    tip.style.left = `${Math.max(0, Math.min(width - tip.offsetWidth, left))}px`;
  };
  box.onpointerleave = () => {
    tip.style.display = 'none';
    svg.querySelector('.cursor')?.setAttribute('visibility', 'hidden');
  };
}

function drawCards() {
  const lines = [
    'the room goes still',
    'if the world gets loud',
    'like it knows my name',
    'your jacket on the chair',
    'your boots by the door',
    'every scar became a lesson',
    'coffee in a paper cup',
  ].map(line => data.hero.find(row => row.l === line));
  const card = (heading, rows) =>
    `<div><i>${heading}</i><i>Suno</i><i>Human</i></div>${rows
      .map(cells => `<div>${cells.map(cell => `<b>${cell}</b>`).join('')}</div>`)
      .join('')}`;

  $('red-card').innerHTML = `${card(
    'Line',
    lines.map(row => [`“${row.l}”`, row.s26, row.hum]),
  )}<p>Suno accounts that posted it in 2026, and human songs that contain it</p>`;
  $('yellow-card').innerHTML = `${card(
    'Word',
    data.top_words.map(row => [row.w, percent(row.ai), percent(row.h)]),
  )}<p>Share of songs using it: ones Suno wrote in 2024, and human ones from 1960 to 2021</p>`;
}

/** Copy-paste lines, with each reworded version indented under the line it varies and its new words highlighted. */
function drawCopiedLines() {
  const rows = new Map(data.hero.map(row => [row.l, row]));
  const variations = data.line_variations;
  const nested = new Set(Object.values(variations).flat());
  const counts = ({ s24, s26, hum }) => [s24, s26, hum].map(count => `<td>${count}</td>`).join('');

  const variation = (line, lead) => {
    const shared = new Set(lead.split(' '));
    const words = line
      .split(' ')
      .map(word => (shared.has(word) ? word : `<b>${word}</b>`))
      .join(' ')
      .replaceAll('</b> <b>', ' ');
    return `<tr class="variation"><td>${tidy(words)}</td>${counts(rows.get(line))}</tr>`;
  };

  const body = [...rows.keys()]
    .filter(line => !nested.has(line))
    .flatMap(line => [
      `<tr><td>${tidy(line)}</td>${counts(rows.get(line))}</tr>`,
      ...(variations[line] ?? []).map(other => variation(other, line)),
    ]);
  $('lines').innerHTML = table(['Line', 'Suno 2024', 'Suno 2026', 'Human'], []) + body.join('');
}

function drawCharts() {
  const suno = 'var(--red)';
  const middle = 'var(--blue)';
  const human = 'var(--grey)';

  drawLines('flood', data.flood, [['v', suno, 'Per 100,000 releases']], {
    max: 950,
    step: 200,
    format: whole,
    marker: { quarter: '2022 Q4', offset: 0.67, label: 'ChatGPT launches' },
  });
  $('flood-table').innerHTML = table(
    ['Quarter', 'Per 100,000', 'Matching releases', 'Labels', 'All releases'],
    data.flood.map(row => [row.q, whole(row.v), whole(row.al), whole(row.lb), whole(row.n)]),
  );
  drawBars('youtube', data.yt, ['blue', 'red'], { format: whole });

  const sizes = [
    ['s', suno, 'Under 1,000'],
    ['m', middle, '1,000 to 100,000'],
    ['l', human, 'Over 100,000'],
  ];
  drawLines('releases', data.size, sizes, { max: 25, step: 5, format: percent });
  $('releases-table').innerHTML = table(
    ['Released', 'All songs', 'Under 1,000', '1,000 to 100,000', 'Over 100,000', 'Songs'],
    data.rel.map(row => {
      const size = data.size.find(other => other.q === row.q) ?? {};
      return [row.q, percent(row.a), percent(size.s), percent(size.m), percent(size.l), whole(row.n)];
    }),
  );

  const versions = [
    ['red', suno, 'All clichés'],
    ['old', middle, '2024 clichés'],
    ['h', human, 'LRCLIB'],
  ];
  drawLines('timeline', data.time, versions, { max: 70, step: 20, format: percent });
  $('timeline-table').innerHTML = table(
    ['Quarter', 'All clichés', '2024 only', 'Songs', 'LRCLIB'],
    data.time.map(row => [row.q, percent(row.red), percent(row.old), row.n ? whole(row.n) : '–', percent(row.h)]),
  );

  const track = (word, name = word) => [name, '', ...data.track[word]];
  const outgoing = ['shadow', 'whisper', 'echo', 'dance', 'secret', 'endless', 'laughter', 'chaos'];
  const incoming = ['name', 'whole', 'room', 'quiet', 'scar', 'kept'];
  const eras = ['blue', 'red', 'grey'];
  drawBars(
    'words-out',
    outgoing.map(word => track(word)),
    eras,
    { max: 30 },
  );
  drawBars(
    'words-in',
    [...incoming.map(word => track(word)), track('boot', 'boots'), track('fold', 'folded, folding')],
    eras,
    {
      max: 30,
    },
  );

  const lastIsHuman = rows => i => (i === rows.length - 1 ? 'grey' : 'red');
  drawBars('platforms', data.pf, lastIsHuman(data.pf));
  drawBars('titles', data.titles, lastIsHuman(data.titles), { format: value => `1 in ${whole(100 / value)}` });

  drawBars('turns', data.turns, eras);
  drawBars('suno-turns', data.written_turns, ['red', 'grey']);
  drawBars('structure', data.structure, ['red', 'grey']);

  $('rhymes').innerHTML = data.rhymes
    .slice(0, PER_PAGE)
    .map(row => chip(row.p, percent(row.ai), times(row.x)))
    .join('');
  $('missing').innerHTML = data.miss.map(row => chip(row.w, percent(row.h), percent(row.a))).join('');
}

// Word and phrase lists

const eraButtons = chosen =>
  ['2024', '2026']
    .map(era => `<button aria-pressed="${era === chosen}" data-era="${era}">${era} clichés</button>`)
    .join('');

function setUpWords() {
  const ALL = 'All';
  const OTHER = 'Everything else';
  const themes = [ALL, ...new Set(data.words.map(word => word.t).filter(theme => theme !== OTHER)), OTHER];
  const notes = {
    2024:
      `${data.words.length} words that lyrics written by Suno in 2024 lean on. Each is at least 4 times more common ` +
      'than in human songs, and at least twice in every genre. The numbers are the share of songs using it, then how over-used it is.',
    2026:
      `${data.new.length} words that grew between late 2024 and mid-2026 and are now clearly over-used in posted Suno songs, ` +
      'across genres. The numbers are the share of songs using it in the first 150 words, then how over-used it is.',
  };
  let era = '2024';
  let theme = 'Whispers & echoes';
  let shown = [];

  function draw() {
    const query = $('word-search').value.toLowerCase().trim();
    const order = $('word-order').value;
    const words = era === '2024' ? data.words.filter(word => theme === ALL || word.t === theme) : data.new;
    shown = words
      .filter(word => !query || word.forms.some(form => form.includes(query)))
      .sort((a, b) => (order === 'w' ? a.w.localeCompare(b.w) : b[order] - a[order]));

    $('word-era').innerHTML = eraButtons(era);
    $('word-note').textContent = notes[era];
    $('word-count').textContent = `${shown.length} ${shown.length === 1 ? 'word' : 'words'}`;
    $('word-list').innerHTML =
      shown.map(word => chip(word.w, percent(word.ai), times(word.x))).join('') ||
      'No match. That word isn’t a red flag here.';
    $('word-themes').innerHTML =
      era === '2024'
        ? themes.map(name => `<button aria-pressed="${name === theme}">${escapeHtml(name)}</button>`).join('')
        : '';
  }

  $('word-era').onclick = ({ target }) => {
    if (!target.dataset.era) return;
    era = target.dataset.era;
    draw();
  };
  $('word-themes').onclick = ({ target }) => {
    if (target.tagName !== 'BUTTON') return;
    theme = target.textContent;
    draw();
  };
  $('word-search').oninput = () => {
    theme = ALL; // search the whole list, not just the open theme
    draw();
  };
  $('word-order').onchange = draw;
  $('word-copy').onclick = async () => {
    try {
      await navigator.clipboard.writeText(shown.map(word => word.w).join(', '));
      $('word-copy').textContent = `Copied ${shown.length}`;
    } catch {
      $('word-copy').textContent = 'Copy was blocked';
    }
    setTimeout(() => ($('word-copy').textContent = 'Copy shown words'), 1800);
  };
  draw();
}

function setUpPhrases() {
  let era = '2026';
  let showAll = false;

  function draw() {
    const phrases = era === '2024' ? data.phrases : data.ph26;
    const query = $('phrase-search').value.toLowerCase().trim();
    const found = phrases.filter(phrase => phrase.p.includes(query));
    const shown = showAll || query ? found : found.slice(0, PER_PAGE);
    $('phrase-era').innerHTML = eraButtons(era);
    $('phrase-list').innerHTML =
      shown.map(phrase => chip(phrase.p, percent(phrase.ai), times(phrase.x))).join('') || 'No match.';
    $('phrase-more').textContent = showAll ? 'Show fewer' : `Show all ${phrases.length}`;
  }

  $('phrase-era').onclick = ({ target }) => {
    if (!target.dataset.era) return;
    era = target.dataset.era;
    draw();
  };
  $('phrase-search').oninput = draw;
  $('phrase-more').onclick = () => {
    showAll = !showAll;
    draw();
  };
  draw();
}

// Lyrics checker

function setUpChecker() {
  const { analyse, list2024, list2026 } = window.createChecker(data);
  const copiedLines = new Map(data.hero.map(row => [row.l, row]));
  const stockPhrases = new Map([
    ...data.phrases.map(row => [row.p, { ...row, era: '2024' }]),
    ...data.ph26.map(row => [row.p, { ...row, era: '2026' }]),
  ]);
  const quote = name => `“${escapeHtml(tidy(name))}”`;
  let reasonsByMark = [];

  /** Reasons to highlight that carry no weight of their own: list words, stock phrases, copied lines and disguises. */
  function extraReasons(line) {
    const found = [];
    const words = line.map(token => token.word);
    line.forEach((token, i) => {
      const add = (reason, last = i) => found.push({ start: token.start, end: line[last].end, reason });

      const era = list2026.has(token.word) ? '2026' : '2024';
      const listed = (era === '2026' ? list2026 : list2024).get(token.word);
      if (listed) {
        const text = `On the ${era} list and counts towards the card. ${listed.x} times more common in Suno songs.`;
        add({ id: `list:${listed.w}`, kind: `${era} cliché`, name: listed.w, weight: 0.01, text });
      }
      if (token.disguised) {
        const text = 'Spelled oddly here, but read as this word.';
        add({ id: `disguise:${token.word}`, kind: 'Disguise', name: token.word, weight: 0.01, text });
      }
      for (let size = 2; size < 9 && i + size <= words.length; size++) {
        const name = words.slice(i, i + size).join(' ');
        const stock = stockPhrases.get(name);
        const copied = copiedLines.get(name);
        if (stock) {
          const text = `${stock.x} times more common in Suno songs than in human ones.`;
          add(
            { id: `stock:${name}`, kind: `${stock.era} stock phrase`, name, weight: 0.01, text, phrase: true },
            i + size - 1,
          );
        }
        if (copied) {
          const text =
            `Posted word for word by ${copied.s26} Suno accounts in 2026. ` +
            `Found in ${copied.hum || 'none'} of the ${HUMAN_SONGS} human songs we searched.`;
          add({ id: `line:${name}`, kind: 'Copy-paste line', name, weight: 0.6, text, phrase: true }, i + size - 1);
        }
      }
    });
    return found;
  }

  /** Signs are found in unique lines, so repeat them on every copy of each line. */
  function findHighlights({ lines, uniqueLines, hits }) {
    const key = line => line.map(token => token.word).join(' ');
    const firstCopy = new Map(uniqueLines.map((line, i) => [key(line), i]));
    return lines.flatMap(line => {
      const number = firstCopy.get(key(line));
      const original = uniqueLines[number];
      const repeated = hits
        .filter(hit => hit.line === number)
        .map(({ sign, start, end }) => ({
          start: line[original.findIndex(token => token.start === start)].start,
          end: line[original.findIndex(token => token.end === end)].end,
          reason: sign,
        }));
      return [...repeated, ...extraReasons(line)];
    });
  }

  /** Drop stock phrases that sit inside a longer match, and put the heaviest reason first. */
  function tidyReasons(highlights) {
    const reasons = [...new Map(highlights.map(({ reason }) => [reason.id, reason])).values()];
    return reasons
      .filter(
        reason =>
          !reason.id.startsWith('stock:') ||
          !reasons.some(other => other !== reason && other.phrase && ` ${other.name} `.includes(` ${reason.name} `)),
      )
      .sort((a, b) => Math.abs(b.weight) - Math.abs(a.weight));
  }

  function markUp(text, highlights) {
    const cuts = [...new Set([0, text.length, ...highlights.flatMap(h => [h.start, h.end])])].sort((a, b) => a - b);
    const starting = Map.groupBy(highlights, h => h.start);
    const open = new Set();
    reasonsByMark = [];
    return cuts
      .slice(0, -1)
      .map((from, i) => {
        for (const highlight of open) if (highlight.end <= from) open.delete(highlight);
        for (const highlight of starting.get(from) ?? []) open.add(highlight);
        const piece = escapeHtml(text.slice(from, cuts[i + 1]));
        if (!open.size) return piece;
        const reasons = tidyReasons([...open]);
        const total = reasons.reduce((weight, reason) => weight + reason.weight, 0);
        const size = Math.abs(total);
        const strength = size >= 0.8 ? 3 : size >= 0.35 ? 2 : 1;
        reasonsByMark.push(reasons);
        return `<mark class="${total > 0 ? 'slop' : 'human'}-${strength}" data-i="${reasonsByMark.length - 1}">${piece}</mark>`;
      })
      .join('');
  }

  function verdict(score) {
    if (score >= 95) return 'Magnificent. The button did all the work.';
    if (score >= 80) return 'You clicked it three times, didn’t you?';
    if (score >= 50) return 'Only 1 in 20 human songs scores this high.';
    if (score >= 25) return 'A few suspicious candles lit in the kitchen.';
    if (score >= 10) return 'Mostly tasteful.';
    return 'Suspiciously tasteful.';
  }

  const shownScore = result => Math.max(1, Math.min(99, Math.round(result.score)));

  function drawScore(result) {
    const { refusal, words, card, openingWords, uniqueWords } = result;
    const score = refusal ? null : shownScore(result);
    const disguised = [...new Set(words.filter(token => token.disguised).map(token => token.word))];
    const colours = refusal ? null : window.heatColours(window.slopHeat(score, card));

    $('share-score').hidden = Boolean(refusal);
    $('score').textContent = refusal ? '–' : `${score}%`;
    $('score-box').style.background = colours ? `linear-gradient(100deg, ${colours.from}, ${colours.to})` : '';
    $('score-box').style.color = colours?.ink ?? '';
    $('score-bar').firstElementChild.style.width = `${score ?? 0}%`;
    $('score-title').textContent = refusal ? (words.length ? 'No score' : 'Nothing to check yet') : 'tasteless slop';
    $('score-text').textContent =
      refusal ||
      [
        verdict(score),
        card >= 7 && `${card} different clichés in the first ${openingWords} words.`,
        uniqueWords < 80 && 'That’s short, so treat it as a hint.',
        disguised.length > 1 && `Nice try with the spelling: ${disguised.slice(0, 4).join(', ')}.`,
      ]
        .filter(Boolean)
        .join(' ');
  }

  function drawReasons({ refusal, worst, allFours }, highlights) {
    const signs = [...new Map(worst.flatMap(stretch => [...stretch.signs])).values()].sort(
      (a, b) => b.weight - a.weight,
    );
    const names = list => list.map(sign => quote(sign.name)).join(', ');
    const copied = [
      ...new Set(highlights.filter(h => h.reason.id.startsWith('line:')).map(h => quote(h.reason.name))),
    ].join(', ');
    const slop = names(signs.filter(sign => sign.weight > 0.15).slice(0, 8));
    const human = names(
      signs
        .filter(sign => sign.weight < -0.1)
        .slice(-6)
        .reverse(),
    );
    const slopCount = signs.filter(sign => sign.weight > 0).length;

    $('reasons').innerHTML = refusal
      ? ''
      : [
          copied && `<p><b>Copy-paste lines:</b> ${copied}</p>`,
          slop && `<p><b>Worst offences:</b> ${slop}</p>`,
          human && `<p><b>In your defence:</b> ${human}</p>`,
          allFours && '<p><b>Structure:</b> every verse is exactly four lines, a classic AI habit.</p>',
          `<p class="note">${slopCount} slop signs and ${signs.length - slopCount} human signs counted.</p>`,
        ]
          .filter(Boolean)
          .join('');
  }

  function check(text = $('lyrics').value) {
    const result = analyse(text);
    const highlights = findHighlights(result);
    drawScore(result);
    $('marked').innerHTML = markUp(text, highlights);
    hideTip();
    drawReasons(result, highlights);
  }

  const share = value => (value < 0.1 ? 'under 0.1%' : percent(value));

  function explain(reason) {
    if (reason.text) return reason.text;
    const size = Math.abs(reason.weight);
    const strength = size >= 0.4 ? 'Strong' : size >= 0.2 ? 'Medium' : 'Weak';
    const side = reason.weight > 0 ? 'slop' : 'human';
    return `In ${share(reason.ai)} of AI songs and ${share(reason.human)} of human songs. ${strength} ${side} sign.`;
  }

  const tip = $('mark-tip');
  const hideTip = () => (tip.style.display = 'none');

  function showTip(event) {
    const mark = event.target.closest('mark');
    if (!mark) return hideTip();
    const reasons = reasonsByMark[mark.dataset.i];
    const more = reasons.length - 6;
    tip.innerHTML =
      reasons
        .slice(0, 6)
        .map(reason => `<div><b>${escapeHtml(`${reason.kind}: ${tidy(reason.name)}`)}</b><br>${explain(reason)}</div>`)
        .join('') + (more > 0 ? `<div>And ${more} more ${more === 1 ? 'reason' : 'reasons'}.</div>` : '');
    tip.style.display = 'block';

    // A highlight can wrap, so place the tip under the part being pointed at.
    const area = $('marked-area').getBoundingClientRect();
    const boxes = [...mark.getClientRects()];
    const box = boxes.find(b => event.clientY >= b.top - 2 && event.clientY <= b.bottom + 2) ?? boxes[0];
    tip.style.left = `${Math.max(0, Math.min(area.width - tip.offsetWidth, box.left - area.left))}px`;
    tip.style.top = `${box.bottom - area.top + 6}px`;
  }

  function load(text) {
    if (typing) stopTyping();
    $('generate-status').textContent = note;
    $('lyrics').value = text;
    check();
  }

  // Slop generator: types a song into the box in small pieces, scoring it as it goes. A second click skips to the end.
  const note = $('generate-status').textContent;
  let song = [];
  let typing = null;

  function stopTyping() {
    clearInterval(typing);
    typing = null;
    $('lyrics').readOnly = false;
    $('generate').textContent = 'Generate slop';
    $('score-box').setAttribute('aria-live', 'polite');
  }

  function showProgress(done) {
    $('generate-status').textContent = `${done} of ${song.length} tokens. This isn’t actual AI btw`;
  }

  function finishSong() {
    load(song.join(''));
    showProgress(song.length);
    $('lyrics').scrollTop = $('lyrics').scrollHeight;
  }

  $('generate').onclick = () => {
    if (typing) return finishSong();
    song = window.toTokens(window.writeSlop());
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return finishSong();
    load('');
    $('lyrics').readOnly = true;
    $('generate').textContent = 'Skip';
    $('score-box').setAttribute('aria-live', 'off');
    let done = 0;
    typing = setInterval(() => {
      done += 1;
      if (done === song.length) return finishSong();
      const text = song.slice(0, done).join('');
      $('lyrics').value = `${text}▍`;
      $('lyrics').scrollTop = $('lyrics').scrollHeight;
      showProgress(done);
      if (done % 8 === 0) check(text);
    }, 20);
  };

  // The button at the top of the page goes to the checker and starts a song.
  $('start-slop').onclick = () => {
    if (!typing) $('generate').click();
  };

  // Score card
  function cardContents(result, score) {
    const signs = [...new Map(result.worst.flatMap(stretch => [...stretch.signs])).values()];
    const slop = signs.filter(sign => sign.weight > 0).sort((a, b) => b.weight - a.weight);
    const human = signs.filter(sign => sign.weight < 0).sort((a, b) => a.weight - b.weight);
    const copied = findHighlights(result).filter(h => h.reason.id.startsWith('line:'));

    const shown = [];
    for (const sign of score >= 50 ? slop : human) {
      const repeats = shown.some(
        ({ name }) => ` ${name} `.includes(` ${sign.name} `) || ` ${sign.name} `.includes(` ${name} `),
      );
      if (!repeats) shown.push(sign);
      if (shown.length === 7) break;
    }
    const typicalScore = name => data.slop.val.find(row => row[0] === name)[3];
    return {
      score,
      colours: window.heatColours(window.slopHeat(score, result.card)),
      counts: [
        [whole(result.words.length), 'Words'],
        [slop.length, 'Slop signs'],
        [human.length, 'Human signs'],
        [new Set(copied.map(h => h.reason.id)).size, 'Copy-paste lines'],
      ],
      heading: score >= 50 ? 'Worst offences' : 'In its defence',
      signs: shown.map(sign => ({
        name: tidy(sign.name),
        kind: sign.kind.toLowerCase(),
        ai: share(sign.ai),
        human: share(sign.human),
      })),
      typical: [
        ['Typical human song', typicalScore('Humans, up to 2022')],
        ['Typical Suno song, 2026', typicalScore('Suno, 2026')],
      ],
    };
  }

  let cardFile = null;

  async function shareScore() {
    const result = analyse($('lyrics').value.replace('▍', ''));
    if (result.refusal) return;
    const score = shownScore(result);
    const card = cardContents(result, score);
    const canvas = await window.drawScoreCard(card);
    const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/png'));
    cardFile = new File([blob], 'tasteless-score.png', { type: 'image/png' });

    $('card-image').src = canvas.toDataURL();
    await $('card-image').decode();
    const table = card.signs.map(sign => `${sign.name}, ${sign.ai} of AI songs and ${sign.human} of human songs`);
    $('card-image').alt = `${score}% tasteless slop. ${card.heading}: ${table.join('; ')}.`;
    $('card-save').href = $('card-image').src;
    $('card-share').hidden = !navigator.canShare?.({ files: [cardFile] });
    const emoji = card.colours?.emoji ?? '⬜';
    const tweet = new URL('https://twitter.com/intent/tweet');
    tweet.searchParams.set('text', `${emoji} These lyrics are ${score}% tasteless slop. ${verdict(score)}`);
    tweet.searchParams.set('url', 'https://tasteless.igerman.cc/#detector');
    $('card-post').href = tweet;
    $('card-copy').textContent = 'Copy image';
    $('card-dialog').showModal();
  }

  $('share-score').onclick = shareScore;
  $('card-copy').onclick = async () => {
    try {
      await navigator.clipboard.write([new ClipboardItem({ 'image/png': cardFile })]);
      $('card-copy').textContent = 'Copied';
    } catch {
      $('card-copy').textContent = 'Copy was blocked, save it instead';
    }
  };
  $('card-share').onclick = () => navigator.share({ files: [cardFile] }).catch(() => {}); // closing the share sheet is fine
  $('card-close').onclick = () => $('card-dialog').close();
  $('card-dialog').onclick = ({ target }) => {
    if (target === $('card-dialog')) $('card-dialog').close(); // a click outside the card
  };

  $('marked').onpointerover = showTip;
  $('marked').onclick = showTip;
  $('marked').onscroll = hideTip;
  $('marked-area').onpointerleave = event => {
    if (event.pointerType === 'mouse') hideTip();
  };
  $('lyrics').oninput = () => {
    $('generate-status').textContent = note; // the text is no longer the generated song
    check();
  };
  $('load-2026').onclick = () => load(SAMPLE_2026);
  $('load-2024').onclick = () => load(SAMPLE_2024);
  $('clear').onclick = () => {
    load('');
    $('lyrics').focus();
  };

  const { slop } = data;
  const signCount = slop.w.length + slop.p.length + slop.r.length + slop.t.length;
  $('score-method').textContent =
    `The score weighs ${whole(signCount)} words, phrases, rhymes and turns, plus line lengths, verse shapes and how often ` +
    `you say “I” and “you”. Each got its weight from ${whole(slop.n[0])} Suno songs and ${whole(slop.n[1])} human ones, ` +
    `last updated on ${data.upd}. Some count as slop, some as signs of a human.`;
  $('score-table').innerHTML = table(
    ['Songs', 'Typical score', 'Scoring 50% or more', 'Tested'],
    slop.val.map(([name, songs, over, typical]) => [name, `${typical}%`, `${Math.round(over)}%`, whole(songs)]),
  );
  $('score-attacks').textContent = data.game;

  load(SAMPLE_2026);
}

/** Pick light or dark. Picking what the system already uses forgets the choice, so the page follows the system again. */
function setUpTheme() {
  const root = document.documentElement;
  const systemDark = window.matchMedia('(prefers-color-scheme: dark)');
  const system = () => (systemDark.matches ? 'dark' : 'light');
  const buttons = $('theme').querySelectorAll('button');

  function showCurrent() {
    const current = root.dataset.theme || system();
    for (const button of buttons) button.setAttribute('aria-pressed', button.dataset.themeChoice === current);
  }

  function choose(theme) {
    const followSystem = theme === system();
    if (followSystem) delete root.dataset.theme;
    else root.dataset.theme = theme;
    try {
      if (followSystem) localStorage.removeItem('theme');
      else localStorage.setItem('theme', theme);
    } catch {
      // Storage is blocked, so the choice lasts until the page closes.
    }
    showCurrent();
  }

  for (const button of buttons) button.onclick = () => choose(button.dataset.themeChoice);
  systemDark.addEventListener('change', showCurrent);
  new MutationObserver(showCurrent).observe(root, { attributeFilter: ['data-theme'] });
  showCurrent();
}

/** Fill the menu with every main section. */
function setUpMenu() {
  const titles = [...document.querySelectorAll('h2 .anchor')];
  $('menu').firstElementChild.innerHTML = titles
    .map(title => `<a href="${title.getAttribute('href')}">${escapeHtml(title.textContent.trim())}</a>`)
    .join('');
  $('menu').onclick = ({ target }) => {
    if (target.closest('a')) $('menu').hidePopover();
  };
}

/** Clicking a section title puts its link in the address bar, and copies it too. */
function setUpAnchors() {
  if (window.self !== window.top) return; // inside a frame, this page's address isn't the one people should share
  document.addEventListener('click', async ({ target }) => {
    const anchor = target.closest('.anchor');
    if (!anchor) return;
    try {
      await navigator.clipboard.writeText(anchor.href);
      anchor.dataset.copied = '';
      setTimeout(() => delete anchor.dataset.copied, 1800);
    } catch {
      // The link is still in the address bar.
    }
  });
}

setUpTheme();
setUpMenu();
setUpAnchors();
drawCards();
drawCharts();
drawCopiedLines();
setUpWords();
setUpPhrases();
setUpChecker();
