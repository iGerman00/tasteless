// The slop generator. There is no AI in here. It fills the sentence moulds that AI songs reuse with the words, phrases and
// rhymes in data.js, and picks each one about as often as real AI songs do. The two eras are 2024's neon and 2026's kitchen.

const list = text => text.split(' ');

// What each word can do in a sentence. All of them come from data.js, which decides how often they turn up.
const GRAMMAR = {
  things: list(
    'night light sky spark dark air fight flame crowd soul maze haze breeze trees dreams streams chains veins sea crown ' +
      'song skies lights beams street heat storm dawn dust sound halls walls gloom room stars scars land path tide moon ' +
      'tune game stage cage glass past core mist void bloom chain pain skin space line world doom throne steel streets ' +
      'seams thrill rhythm chaos silence shadows echoes neon code fire rain noise quiet door floorboards porch frame ' +
      'stone wall hall track sun screams tongue chest sink chair hallway tile moonlight twilight midnight wind ashes heart smoke coat season wreckage static storms',
  ),
  actions: list(
    'fly fall call play glow flow keep sleep roam gleam scream belong know stand sway rise thrive hide go grow ride ' +
      'collide soar shine spin creep weep climb ignite unfold hold dance fight chase turn survive speak stay',
  ),
  feelings: list(
    'bright tight right free near clear proud loud strong bold cold old deep high tall true blue sweet wide slow warm ' +
      'alive grand divine alone real low whole still thin weak',
  ),
  dancers: list(
    'shadows whispers echoes dreams hearts heartbeats stars secrets spirits lights ghosts voices legends skies',
  ),
  dances: list(
    'dance collide ignite align intertwine unite whisper echo glow rise shimmer linger flicker unfold twist creep',
  ),
  shiny: list(
    'neon endless silent velvet electric digital golden crimson cosmic timeless shattered hidden ancient boundless ' +
      'infinite crystal distant gentle starry moonlit fierce vibrant untold wild synthetic',
  ),
  grand: list(
    'chaos silence rhythm void magic harmony embrace realm labyrinth galaxy midnight twilight symphony melody mystery ' +
      'haze maze storm moonlight thunder battle journey legacy matrix static gloom cosmos',
  ),
  moments: list('step heartbeat glance shadow beat moment whisper breath note secret spark scar dream story'),
  belongings: list(
    'coat jacket cup map chair mirror clock crown coin bowl jar receipt boot shoe sleeve shelf grin laugh',
  ),
  dirt: list('dust mud salt ash rust rain static smoke'),
  places: list('boots skin tongue sleeve chest coat hands palm'),
  wounds: list('scar storm promise mile road prayer silence goodbye bruise breath wound tear door sunrise season loss'),
  rooms: list('room world block place yard hallway porch'),
  moods: list('quiet still heavy loud slow thin steady bare silver'),
  chores: list('fold carry hold borrow bend trade wear'),
};

// Rhyme words that need a phrase of their own.
const SPECIAL_ENDINGS = {
  again: ['and I say it again', 'and here we go again'],
  same: ['and nothing stays the same'],
  more: ['one step more', 'and a little bit more'],
  mine: ['and I call it mine', 'your hand in mine'],
  way: ['and we find our way', 'somewhere along the way'],
  day: ['like the break of day', 'at the end of the day'],
  there: ['like you were always there'],
  care: ['without a care'],
  told: ['a story told', 'every tale they told'],
  untold: ['with stories untold'],
  gold: ['like a map in gold'],
  life: ['the rhythm of life'],
  strife: ['through the pain and strife'],
  home: ['all the way home'],
  sight: ['oh what a sight', 'with no end in sight'],
  flight: ['as we take flight', 'watch our dreams take flight'],
  delight: ['oh pure delight'],
  embrace: ["in the night's embrace"],
  grace: ['with a little grace'],
  place: ['and it fell into place'],
  tonight: ['and we own it tonight'],
  smile: ['with a crooked smile'],
  while: ['just a little while'],
};

// Openers and endings. A name in {braces} is a list above, and phrases are taken from the page's own lists.
const ERAS = {
  2024: {
    titles: [
      'Echoes of {grand}',
      'Whispers in the {grand}',
      'Neon {dancers}',
      'Velvet {grand}',
      'Midnight {dancers}',
      'Chasing {dancers}',
      '{shiny} {dancers}',
    ],
    openers: [
      '{dancers} {dances}',
      '{shiny} {dancers} {dances}',
      'every {moments} a {moments}',
      'in the {grand} we {actions}',
      'where {dancers} {dances}',
      'through the {grand} and the {grand}',
      'from {grand} to {grand}',
      'with every {moments}',
      '{dancers} on fire, {dancers} ablaze',
      'in a world of {shiny} {dancers}',
      'lost in the {shiny} {grand}',
      'echoes of {shiny} {dancers}',
      '{phrase}',
      '{phrase}',
      '{phrase}',
    ],
    things: ['through the {shiny} *', 'beneath the {shiny} *', 'in the {shiny} *', 'dancing in the *', 'lost in the *'],
    actions: ['together we *', 'as we *', 'watch us *', 'in the {grand} we *'],
    feelings: ['burning so *', 'forever *', 'wild and *', 'shining *', 'feels so *'],
    name: ['whispering your name', 'calling out my name'],
    asides: ['(Whoa-oh, {phrase})', '(Oh-oh, {dancers} {dances})', '(Yeah, {phrase})'],
  },
  2026: {
    titles: [
      'Your {belongings} by the Door',
      'The Whole {rooms}',
      '{dirt} on My {places}',
      'Say My Name {moods}',
      '{line}',
    ],
    openers: [
      'your {belongings} by the door',
      'your {belongings} on the chair',
      '{dirt} on my {places}',
      'every {wounds}, every {wounds}',
      'every {wounds} became a {belongings}',
      'the whole {rooms} goes {moods}',
      'let the whole {rooms} get {moods}',
      'I learned to {chores} the {wounds}',
      'you taught me how to {chores}',
      'I kept your {belongings}',
      'one small {belongings}',
      'like a {wounds}, like a {wounds}',
      'when the {rooms} gets {moods}',
      'your name on my {places}',
      '{line}',
      '{line}',
      '{line}',
    ],
    things: ['by the *', 'still warm from the *', 'and I carry the *', 'against the *', 'one hand on the *'],
    actions: ['and I still *', 'learning how to *', 'and somehow we *', 'just to watch you *'],
    feelings: ['and somehow *', 'still *', 'a little *', 'but the {rooms} feels *'],
    name: ['like it knows my name', 'and you said my name', 'like it knew my name'],
    asides: ['(Say it slow, say it slow)', '(Every {wounds}, every {wounds})', '({line})'],
  },
};

const STRUCTURES = [
  ['Verse 1', 'Chorus', 'Verse 2', 'Chorus', 'Bridge', 'Final Chorus'],
  ['Verse 1', 'Pre-Chorus', 'Chorus', 'Verse 2', 'Bridge', 'Final Chorus'],
  ['Intro', 'Verse 1', 'Chorus', 'Verse 2', 'Chorus', 'Outro'],
];

const capital = text => text.replace(/[a-z]/i, letter => letter.toUpperCase());

/** Pick from [item, weight] pairs. Heavier ones come up more, and `used` stops repeats until everything has had a turn. */
function pick(pairs, used) {
  let left = pairs.filter(([item]) => !used.has(item));
  if (!left.length) {
    for (const [item] of pairs) used.delete(item);
    left = pairs;
  }
  let at = Math.random() * left.reduce((total, [, weight]) => total + weight, 0);
  const [chosen] = left.find(([, weight]) => (at -= weight) <= 0) ?? left.at(-1);
  used.add(chosen);
  return chosen;
}

/** Turn the page's data into weighted lists for one era. */
function loadEra(data, year) {
  const is2026 = year === '2026';
  const rate = new Map();
  const wordLists = is2026 ? [data.words, data.new] : [data.new, data.words]; // the later list wins
  for (const word of wordLists.flat()) for (const form of word.forms) rate.set(form, word.ai);

  const lists = {};
  for (const [name, words] of Object.entries(GRAMMAR)) lists[name] = words.map(word => [word, rate.get(word) ?? 2]);

  const lastWord = text => text.split(' ').at(-1);
  const things = new Set([...GRAMMAR.things, ...GRAMMAR.grand, ...GRAMMAR.dancers]);
  const phrases = (is2026 ? data.ph26 : data.phrases).map(row => [row.p, row.ai]);
  const starts = /^(in|on|by|under|beneath|through|like|from) \w+ /;
  const settings = phrases.filter(
    ([phrase]) => starts.test(phrase) && things.has(lastWord(phrase)) && phrase !== 'in a world',
  );
  const scenes = phrases.filter(([phrase]) => {
    const [first, second, ...rest] = phrase.split(' ');
    if (rest.length)
      return GRAMMAR.dancers.includes(first) && /^(in|of|through)$/.test(second) && things.has(rest.at(-1));
    return (
      (GRAMMAR.dancers.includes(first) && GRAMMAR.dances.includes(second)) || (/ing$/.test(first) && things.has(second))
    );
  });
  lists.phrase = [...settings, ...scenes];
  lists.line = data.hero.filter(row => row.s26 > row.s24).map(row => [row.l.replace(/^i dont /, "I don't "), row.s26]);

  const wordKind = word => ['things', 'actions', 'feelings'].find(kind => GRAMMAR[kind].includes(word));
  const special = { ...SPECIAL_ENDINGS, name: ERAS[year].name };
  const usable = word => special[word] || wordKind(word);
  const rhymes = is2026
    ? data.slop.r.filter(([, weight]) => weight > 0).map(([pair, , ai]) => [pair, ai])
    : data.rhymes.map(row => [row.p, row.ai]);

  return {
    ...ERAS[year],
    lists,
    special,
    wordKind,
    settings,
    rhymes: rhymes.filter(([pair]) => pair.split(' / ').every(usable)),
  };
}

function writeSlop(data = window.TASTELESS, year = Math.random() < 0.5 ? '2024' : '2026') {
  const era = loadEra(data, year);
  const used = new Set();
  const any = items =>
    pick(
      items.map(item => [item, 1]),
      used,
    );
  const fill = mould =>
    mould
      .replace(/\{(\w+)\}/g, (_, name) => pick(era.lists[name], used))
      .replace(/\ba (?=[aeiou])/g, 'an ')
      .replace(/\bi\b/g, 'I');

  function ending(word) {
    if (era.special[word]) return any(era.special[word]);
    // Half the time, use a real phrase that ends in this word, if there is one.
    const real = era.settings.filter(([phrase]) => phrase.endsWith(` ${word}`) && !used.has(phrase));
    if (real.length && Math.random() < 0.5) return pick(real, used);
    return fill(any(era[era.wordKind(word)])).replace('*', word);
  }

  function couplet() {
    const fresh = era.rhymes.filter(([pair]) => !pair.split(' / ').some(word => used.has(word)));
    const words = pick(fresh.length ? fresh : era.rhymes, used).split(' / ');
    for (const word of words) used.add(word);
    if (Math.random() < 0.5) words.reverse();
    return words.map(word => capital(`${fill(any(era.openers))}, ${ending(word)}`));
  }

  const chorus = [...couplet(), ...couplet()].join('\n');
  const sections = any(STRUCTURES).map(name => {
    let lines;
    if (name.includes('Chorus') && name !== 'Pre-Chorus') lines = chorus;
    else if (/Verse/.test(name)) lines = [...couplet(), ...couplet()].join('\n');
    else {
      const aside = fill(any(era.asides));
      lines = [...couplet(), capital(aside), capital(aside)].join('\n');
    }
    return `[${name}]\n${lines}`;
  });

  const title = fill(any(era.titles)).replace(/(^|\s)[a-z]/g, letter => letter.toUpperCase());
  return [`[Title: ${title}]`, ...sections].join('\n\n');
}

/** Cut text into short pieces, the way a language model hands it over. */
const toTokens = text => text.match(/\s*\S{1,4}/g) ?? [];

window.writeSlop = writeSlop;
window.toTokens = toTokens;
