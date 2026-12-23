// The slop generator. writeSlop() returns a whole song made of clichés. There is no AI in here, and you can't tell.

const SLOP_KITS = [
  {
    // 2024: neon, shadows and whispers
    titles: [
      'Echoes of Neon Dreams',
      'Whispers in the Static',
      'Velvet Shadows',
      'Neon Heartbeat',
      'Echoes of Tomorrow',
    ],
    openers: [
      'Neon shadows dance',
      'Whispers softly call',
      'Echoes of our dreams collide',
      'Every heartbeat sings',
      'Through the chaos we rise',
      'Electric whispers glow',
      'Endless secrets shimmer',
      'Shattered dreams ignite',
      'Every step a story',
      'Hearts on fire, souls ablaze',
      'In the silence shadows play',
      'Lost in the rhythm we sway',
      'Digital echoes fade',
      'Chasing whispers, chasing dreams',
      'Our laughter echoes',
      'Every glance a spark',
    ],
    endings: [
      ['in the pale moonlight', 'through the endless night', 'burning oh so bright', 'as we take our flight'],
      ['in the midnight air', 'floating everywhere', 'like a silent prayer', 'dancing without a care'],
      ['beneath the velvet sky', 'as the stars drift by', 'where the echoes never die', 'and our spirits learn to fly'],
      ['in the neon rain', 'dancing through the pain', 'breaking every chain', 'whispering your name again'],
      ['in the ember glow', 'where the shadows flow', 'more than we could ever know', 'and we never let it go'],
      ['in the city of dreams', 'nothing is as it seems', 'tangled in moonlit beams', 'bursting at the seams'],
    ],
    aside: '(Whoa-oh, in the neon light)',
  },
  {
    // 2026: kitchens, boots and quiet rooms
    titles: ['Your Boots by the Door', 'The Room Goes Still', 'Paper Cup', 'Say My Name Slow', 'Every Scar'],
    openers: [
      'Your boots by the door',
      'Coffee in a paper cup',
      'Dust on my boots',
      'Phone face down',
      'The whole room goes still',
      'I kept your name',
      'Every scar became a story',
      'Say my name slow',
      'Your jacket on the chair',
      'Salt on my skin',
      'Your laugh hits hard',
      'I learned to fold the quiet',
      'Your name on my tongue',
      'When the world gets loud',
      "I don't need perfect",
      'Every road, every mile',
    ],
    endings: [
      ['in the kitchen light', 'still warm from the night', 'and we almost got it right', 'and I still hold on tight'],
      ['folded like a prayer', 'dust still in the air', 'by the kitchen chair', 'like you were always there'],
      ['on the window pane', 'soft as morning rain', 'and I carry the stain', 'like it knows my name'],
      ['on the kitchen floor', 'and I kept the door', "I don't need any more", 'like the time before'],
      ['one small crack at a time', 'and I call it mine', 'every scar in a line', 'and the quiet is fine'],
      ['and the coffee goes cold', 'it was mine to hold', 'like a map I fold', 'every breath I was told'],
    ],
    aside: '(Say it slow, say it slow)',
  },
];

function shuffled(items) {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function writeSlop() {
  const kit = SLOP_KITS[Math.floor(Math.random() * SLOP_KITS.length)];
  const openers = shuffled(kit.openers);
  // Two rhyming couplets per sound, with the sounds spread out through the song.
  const endings = kit.endings.map(shuffled);
  const couplets = [...shuffled(endings.map(e => e.slice(0, 2))), ...shuffled(endings.map(e => e.slice(2)))];

  const couplet = () => couplets.shift().map(ending => `${openers.pop()}, ${ending}`);
  const section = () => [...couplet(), ...couplet()].join('\n');

  const chorus = section();
  return [
    `[Title: ${shuffled(kit.titles)[0]}]`,
    `[Verse 1]\n${section()}`,
    `[Chorus]\n${chorus}`,
    `[Verse 2]\n${section()}`,
    `[Bridge]\n${couplet().join('\n')}\n${kit.aside}\n${kit.aside}`,
    `[Final Chorus]\n${chorus}`,
  ].join('\n\n');
}

/** Cut text into short pieces, the way a language model hands it over. */
const toTokens = text => text.match(/\s*\S{1,4}/g) ?? [];

window.writeSlop = writeSlop;
window.toTokens = toTokens;
