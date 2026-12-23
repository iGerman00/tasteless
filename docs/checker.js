// The slop score. createChecker(data) returns analyse(text), which finds every sign in the text and scores it.
// It mirrors tasteless/slop/, which trains and tests the same rules in Python.

const PRONOUNS = new Set('you your youre youve youll youd yours i im ive ill id me my mine u ya'.split(' '));

const COMMON_WORDS = new Set(
  (
    'the a an and of to in i you me my your we is it on for with that be are im its this no not but so ' +
    'all like just from when what can will do dont youre'
  ).split(' '),
);

const LOOKALIKES = {
  а: 'a',
  е: 'e',
  о: 'o',
  р: 'p',
  с: 'c',
  у: 'y',
  х: 'x',
  і: 'i',
  ј: 'j',
  ѕ: 's',
  һ: 'h',
  ԁ: 'd',
  ո: 'n',
  к: 'k',
  м: 'm',
  т: 't',
  в: 'b',
  н: 'h',
  α: 'a',
  ο: 'o',
  ε: 'e',
  ι: 'i',
  ν: 'v',
  ρ: 'p',
  τ: 't',
  κ: 'k',
  υ: 'u',
  η: 'n',
  ı: 'i',
  ø: 'o',
  ł: 'l',
  đ: 'd',
  ß: 'ss',
  æ: 'ae',
  œ: 'oe',
};

const LEETSPEAK = { 0: 'o', 1: 'i', 3: 'e', 4: 'a', 5: 's', 7: 't', '@': 'a', $: 's', '!': 'i' };

const STRETCH_WORDS = 150;
const STEP_WORDS = 50;

const sum = numbers => numbers.reduce((total, n) => total + n, 0);

/** True if one letter was added, dropped, changed or swapped with its neighbour. */
function oneTypoApart(a, b) {
  let i = 0;
  while (i < Math.min(a.length, b.length) && a[i] === b[i]) i++;
  const x = a.slice(i);
  const y = b.slice(i);
  const changed = x.slice(1) === y.slice(1);
  const added = x.slice(1) === y;
  const dropped = x === y.slice(1);
  const swapped = x[0] === y[1] && x[1] === y[0] && x.slice(2) === y.slice(2);
  return changed || added || dropped || swapped;
}

/** Index the model and the cliché lists by the text they match. */
function buildIndex(data) {
  const { slop } = data;
  const wordSigns = new Map();
  for (const [name, forms, weight, ai, human] of slop.w) {
    const sign = { id: `w:${name}`, kind: 'Word', name, weight: weight / 100, ai, human };
    for (const form of forms) wordSigns.set(form, [...(wordSigns.get(form) ?? []), sign]);
  }

  const signs = (rows, prefix, kind) =>
    new Map(
      rows.map(([name, weight, ai, human]) => [
        name,
        { id: `${prefix}:${name}`, kind, name, weight: weight / 100, ai, human },
      ]),
    );
  const turns = slop.t.map(([name, pattern, weight, ai, human]) => ({
    id: `t:${name}`,
    kind: 'Turn of phrase',
    name,
    weight: weight / 100,
    ai,
    human,
    pattern: new RegExp(pattern, 'g'),
  }));

  const listed = words => new Map(words.flatMap(word => word.forms.map(form => [form, word])));
  const list2024 = listed(data.words);
  const list2026 = listed(data.new);

  // Words someone might try to disguise.
  const cliches = new Set();
  for (const [form, found] of wordSigns) {
    if (form.length > 4 && found.some(sign => sign.weight > 0)) cliches.add(form);
  }
  for (const form of [...list2024.keys(), ...list2026.keys()]) if (form.length > 4) cliches.add(form);

  return {
    wordSigns,
    phraseSigns: signs(slop.p, 'p', 'Phrase'),
    rhymeSigns: signs(slop.r, 'r', 'Rhyme'),
    turns,
    list2024,
    list2026,
    cliches,
    safeWords: new Set(slop.safe.split(' ')),
  };
}

/** Split lines into words, reading lookalikes, leetspeak, s p a c e d letters and near misspellings as the cliché they hide. */
function createReader({ wordSigns, list2024, list2026, cliches, safeWords }) {
  const isKnown = word =>
    [wordSigns, list2024, list2026, safeWords, COMMON_WORDS].some(collection => collection.has(word));

  const byLength = {};
  for (const word of cliches) (byLength[word.length] ??= []).push(word);
  const remembered = new Map();

  function nearestCliche(word) {
    if (word.length < 5 || word.length > 15) return null;
    if (!remembered.has(word)) {
      const candidates = [word.length, word.length + 1, word.length - 1].flatMap(n => byLength[n] ?? []);
      remembered.set(word, candidates.find(cliche => oneTypoApart(word, cliche)) ?? null);
    }
    return remembered.get(word);
  }

  function undoSpelling(word) {
    if (isKnown(word)) return word;
    const single = word.replace(/(.)\1{2,}/g, '$1');
    const double = word.replace(/(.)\1{2,}/g, '$1$1');
    if (cliches.has(single)) return single;
    if (cliches.has(double)) return double;
    return nearestCliche(word) ?? word;
  }

  /** Plain letters, with the place in the original line that each one came from. */
  function plainLetters(line) {
    const starts = [];
    const ends = [];
    let text = '';
    let position = 0;
    for (const char of line) {
      const start = position;
      position += char.length;
      const stripped = char
        .normalize('NFKD')

        .replace(/[\u0300-\u036f\u200b-\u200f\u2060\ufeff\u00ad'’‘ʼ`´]/g, '')
        .toLowerCase();
      for (const letter of stripped) {
        const plain = LOOKALIKES[letter] ?? letter;
        text += plain;
        for (let i = 0; i < plain.length; i++) {
          starts.push(start);
          ends.push(position);
        }
      }
    }
    text = text.replace(/[a-z0134579@$!]+/g, word => {
      const mixed = /[a-z]/.test(word) && /[0134579@$!]/.test(word);
      const ordinary = /^\d+(st|nd|rd|th|s|am|pm|x|k|a|b|d)$/.test(word);
      return mixed && !ordinary ? word.replace(/[0134579@$]|!(?=[a-z])/g, c => LEETSPEAK[c]) : word;
    });
    return { text, starts, ends };
  }

  return function readLine(line, offset) {
    const { text, starts, ends } = plainLetters(line);
    const words = [];

    const push = (raw, at, length, joined) => {
      const start = starts[at];
      const end = ends[at + length - 1];
      const word = undoSpelling(raw);
      const typed = line.slice(start, end).toLowerCase().replace(/[’'‘]/g, '');
      const disguised = cliches.has(word) && (joined || word !== raw || typed !== word);
      words.push({ word, start: offset + start, end: offset + end, disguised });
    };

    const spacedOrWord = /(?<![a-z])[a-z](?:[ ._*-][a-z]){3,}(?![a-z])|[a-z]+(?:[-_.*·][a-z]+)*/g;
    for (const { 0: found, index } of text.matchAll(spacedOrWord)) {
      const parts = found.split(/[^a-z]/);
      const joined = parts.join('');
      const spaced = parts.length > 3 && parts.every(part => part.length === 1);
      if (spaced && (cliches.has(joined) || (joined.length > 4 && nearestCliche(joined)))) {
        push(joined, index, found.length, true);
      } else if (parts.length > 1 && cliches.has(joined) && !parts.every(isKnown)) {
        push(joined, index, found.length, true);
      } else {
        let at = index;
        for (const part of parts) {
          if (part) push(part, at, part.length, false);
          at += part.length + 1;
        }
      }
    }
    return words;
  };
}

const lineKey = line => line.map(token => token.word).join(' ');

/** Split text into lines of words, and note how many lines each section has. Section labels in brackets are skipped. */
function readText(text, readLine) {
  const lines = [];
  const sections = [];
  let offset = 0;
  let sectionLength = 0;
  for (const raw of [...text.split('\n'), '']) {
    const words = readLine(
      raw.replace(/\[[^\]]*\]/g, label => ' '.repeat(label.length)),
      offset,
    );
    if (words.length) {
      sectionLength++;
      lines.push(words);
    } else if (sectionLength) {
      sections.push(sectionLength);
      sectionLength = 0;
    }
    offset += raw.length + 1;
  }
  const seen = new Set();
  const uniqueLines = lines.filter(line => {
    const key = lineKey(line);
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
  return { lines, uniqueLines, allFours: sections.length > 2 && sections.every(n => n === 4) };
}

/** Every sign in the unique lines, as { sign, start, end, line }. A rhyme's second half also has `needs`, its first line. */
function findSigns(lines, { wordSigns, phraseSigns, rhymeSigns, turns }) {
  const hits = [];
  lines.forEach((tokens, line) => {
    const words = tokens.map(token => token.word);

    tokens.forEach((token, i) => {
      for (const sign of wordSigns.get(token.word) ?? []) {
        hits.push({ sign, start: token.start, end: token.end, line });
      }
      for (const size of [2, 3]) {
        const sign = phraseSigns.get(words.slice(i, i + size).join(' '));
        if (sign && i + size <= words.length) {
          hits.push({ sign, start: token.start, end: tokens[i + size - 1].end, line });
        }
      }
    });

    const text = `${words.join(' ')} `;
    const wordStarts = [];
    let at = 0;
    for (const word of words) {
      wordStarts.push(at);
      at += word.length + 1;
    }
    for (const sign of turns) {
      for (const { 0: found, index } of text.matchAll(sign.pattern)) {
        const from = index + (text[index] === ' ' ? 1 : 0);
        const first = wordStarts.findIndex((start, i) => start + words[i].length > from);
        let last = first;
        while (last + 1 < words.length && wordStarts[last + 1] < index + found.trimEnd().length) last++;
        hits.push({ sign, start: tokens[first].start, end: tokens[last].end, line });
        if (!found) break;
      }
    }

    for (const distance of [1, 2]) {
      const other = lines[line + distance];
      if (!other) continue;
      const a = tokens.at(-1);
      const b = other.at(-1);
      const sign = rhymeSigns.get([a.word, b.word].sort().join(' / '));
      if (sign && a.word !== b.word) {
        hits.push({ sign, start: a.start, end: a.end, line });
        hits.push({ sign, start: b.start, end: b.end, line: line + distance, needs: line });
      }
    }
  });
  return hits;
}

/** Score overlapping stretches of about 150 words, sloppiest first. */
function scoreStretches(lines, hits, allFours, model) {
  const hitsByLine = lines.map(() => []);
  for (const hit of hits) hitsByLine[hit.line].push(hit);

  const stretches = [];
  let from = 0;
  while (from < lines.length) {
    let to = from;
    let count = 0;
    while (to < lines.length && count < STRETCH_WORDS) count += lines[to++].length;
    if (count < 100 && stretches.length) break;

    const inside = hitsByLine.slice(from, to).flat();
    const signs = new Map();
    for (const { sign, needs } of inside) if (needs === undefined || needs >= from) signs.set(sign.id, sign);
    // A rhyme only counts if both of its lines are in the stretch.
    for (const sign of [...signs.values()]) {
      if (sign.kind === 'Rhyme' && !inside.some(hit => hit.sign === sign && hit.needs >= from)) signs.delete(sign.id);
    }

    const lengths = lines.slice(from, to).map(line => line.length);
    const mean = count / lengths.length;
    const spread = Math.sqrt(sum(lengths.map(n => (n - mean) ** 2)) / lengths.length) / mean;
    const pronouns =
      lines
        .slice(from, to)
        .flat()
        .filter(token => PRONOUNS.has(token.word)).length / count;
    const weights = [...signs.values()].map(sign => sign.weight);
    const slop = sum(weights.filter(w => w > 0));
    const human = -sum(weights.filter(w => w <= 0));
    const [evenLines, sayingYou, length, fours] = model.st;

    stretches.push({
      signs,
      value:
        slop -
        Math.min(human, model.cap + model.k * slop) + // human credit is limited, so stuffing can't rescue a song
        model.b +
        (evenLines * Math.max(0, 0.35 - spread)) / 0.35 +
        (sayingYou * Math.min(pronouns, 0.2)) / 0.2 +
        (length * Math.min(count, STRETCH_WORDS)) / STRETCH_WORDS +
        fours * allFours,
    });

    if (to >= lines.length) break;
    let skipped = 0;
    while (from < to && skipped < STEP_WORDS) skipped += lines[from++].length;
  }
  return stretches.sort((a, b) => b.value - a.value);
}

function toPercent(value, model) {
  const distance = value - model.mid;
  return 100 / (1 + Math.exp(-distance / (distance > 0 ? model.T2 : model.T)));
}

function createChecker(data) {
  const index = buildIndex(data);
  const readLine = createReader(index);

  function analyse(text) {
    const { lines, uniqueLines, allFours } = readText(text, readLine);
    const words = lines.flat();
    const hits = findSigns(uniqueLines, index);
    const worst = scoreStretches(uniqueLines, hits, allFours, data.slop).slice(0, 2);
    const uniqueWords = sum(uniqueLines.map(line => line.length));
    const commonShare = words.length ? words.filter(t => COMMON_WORDS.has(t.word)).length / words.length : 0;

    let refusal = '';
    if (!words.length) refusal = 'Paste some lyrics on the left.';
    else if (uniqueWords < 40) refusal = 'Too short to score. Give it at least 40 words that aren’t repeats.';
    else if (commonShare < 0.12) refusal = 'This doesn’t read like English sentences, so there’s no score.';

    const opening = words.slice(0, STRETCH_WORDS).map(token => token.word);
    const flagged = new Set();
    for (const word of opening) {
      if (index.list2024.has(word)) flagged.add(`2024 ${index.list2024.get(word).w}`);
      else if (index.list2026.has(word)) flagged.add(`2026 ${index.list2026.get(word).w}`);
    }

    return {
      lines,
      uniqueLines,
      uniqueWords,
      words,
      hits,
      worst,
      allFours,
      refusal,
      openingWords: opening.length,
      card: flagged.size,
      score: refusal ? null : toPercent(sum(worst.map(s => s.value)) / worst.length, data.slop),
    };
  }

  return { analyse, list2024: index.list2024, list2026: index.list2026 };
}

window.createChecker = createChecker;
