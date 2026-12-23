// Draws a score as a 1200 × 675 image that people can share.

const CARD_FONT = 'Archivo, Arial, sans-serif';
const CARD_INK = '#17150e';

// From a mild warning to a sending-off
const HEAT_COLOURS = [
  [0.25, [255, 243, 148]],
  [0.5, [255, 214, 10]],
  [0.85, [249, 115, 22]],
];

/**
 * How hot a score looks, from 0 to 1. Clichés in the first 150 words set it: 7 is halfway and 10 is the top. The score
 * keeps it reasonable: a low one can't look guilty over a few unlucky words, and a high one can't look innocent.
 */
function slopHeat(score, cliches) {
  const between = value => Math.max(0, Math.min(1, value));
  const lowest = between((score - 25) / 50);
  const highest = between((score - 10) / 60);
  return Math.max(lowest, Math.min(highest, between((cliches - 4) / 6)));
}

/** The two ends of a gradient, the text colour and an emoji for a heat, or null if it's too cool for a colour. */
function heatColours(heat) {
  if (heat < 0.25) return null;
  if (heat > 0.9) return { from: '#cf1126', to: '#b00d1f', ink: '#fff', emoji: '🟥' };
  const colourAt = value => {
    const at = Math.max(0.25, Math.min(0.85, value));
    const next = Math.max(
      1,
      HEAT_COLOURS.findIndex(([stop]) => stop >= at),
    );
    const [[low, from], [high, to]] = HEAT_COLOURS.slice(next - 1, next + 1);
    return `rgb(${from.map((channel, i) => Math.round(channel + ((to[i] - channel) * (at - low)) / (high - low))).join(' ')})`;
  };
  return { from: colourAt(heat - 0.1), to: colourAt(heat + 0.1), ink: CARD_INK, emoji: heat > 0.6 ? '🟧' : '🟨' };
}

/**
 * score: 1 to 99. colours: from heatColours. counts: [number, label] pairs. heading and signs: the table, with { name, kind, ai, human } rows.
 * typical: [label, score] pairs to mark on the scale.
 */
async function drawScoreCard({ score, colours, counts, heading, signs, typical }) {
  await Promise.all([400, 600, 800].map(weight => document.fonts.load(`${weight} 40px Archivo`))).catch(() => {});
  const canvas = document.createElement('canvas');
  canvas.width = 1200;
  canvas.height = 675;
  const ctx = canvas.getContext('2d');
  const ink = CARD_INK;
  const mute = '#6b6858';
  const { from, to, ink: panelInk } = colours ?? { from: '#eeecdc', to: '#eeecdc', ink };
  const panel = ctx.createLinearGradient(0, 0, 400, 675);
  panel.addColorStop(0, from);
  panel.addColorStop(1, to);

  const setFont = (size, weight, spacing) => {
    ctx.font = `${weight} ${size}px ${CARD_FONT}`;
    ctx.letterSpacing = `${size * spacing}px`;
  };
  const write = (text, x, y, { size = 24, weight = 400, colour = ink, spacing = 0, align = 'left' } = {}) => {
    setFont(size, weight, spacing);
    ctx.fillStyle = colour;
    ctx.textAlign = align;
    ctx.fillText(text, x, y);
  };
  const box = (x, y, width, height, colour) => {
    ctx.fillStyle = colour;
    ctx.fillRect(x, y, width, height);
  };

  box(0, 0, 1200, 675, '#fdfdf9');

  // Left: the score and what was counted
  box(0, 0, 400, 675, panel);
  write(`${score}%`, 38, 168, { size: 153, weight: 800, colour: panelInk, spacing: -0.05 });
  write('tasteless slop', 42, 222, { size: 38, weight: 800, colour: panelInk, spacing: -0.02 });
  counts.forEach(([number, label], i) => {
    const y = 416 + i * 58;
    ctx.globalAlpha = 0.3;
    box(42, y - 38, 316, 1.5, panelInk);
    ctx.globalAlpha = 1;
    write(label, 42, y, { colour: panelInk });
    write(String(number), 358, y, { weight: 800, colour: panelInk, align: 'right' });
  });

  // Right: the strongest signs, with how common each one is
  const [left, aiColumn, right] = [448, 990, 1152];
  write(heading, left, 70, { size: 28, weight: 800, spacing: -0.01 });
  write('AI songs', aiColumn, 70, { size: 21, colour: mute, align: 'right' });
  write('Human songs', right, 70, { size: 21, colour: mute, align: 'right' });
  signs.forEach(({ name, kind, ai, human }, i) => {
    const y = 126 + i * 60;
    box(left, y - 38, right - left, 1.5, '#dedbc9');
    let size = 27;
    setFont(size, 600, 0);
    while (size > 16 && ctx.measureText(name).width > 330) setFont(--size, 600, 0);
    const width = ctx.measureText(name).width;
    write(name, left, y, { size, weight: 600 });
    write(kind, left + width + 12, y, { size: 19, colour: mute });
    write(ai.replace('under ', '<'), aiColumn, y, { size: 27, weight: 600, align: 'right' });
    write(human.replace('under ', '<'), right, y, { size: 27, align: 'right' });
  });

  // Where the score sits next to typical songs
  const barTop = 548;
  const along = value => left + ((right - left) * value) / 100;
  box(left, barTop, right - left, 14, '#e6e3d2');
  box(left, barTop, along(score) - left, 14, score >= 50 ? '#cf1126' : ink);
  for (const [label, value] of typical) {
    const nearEnd = value > 50;
    box(along(value) - 1.5, barTop - 8, 3, 30, ink);
    write(`${label}: ${value}%`, along(value) + (nearEnd ? 2 : -2), barTop + 48, {
      size: 20,
      colour: mute,
      align: nearEnd ? 'right' : 'left',
    });
  }

  write('Do not use this card to bully or accuse people · tasteless.igerman.cc', right, 646, {
    size: 18,
    colour: mute,
    align: 'right',
  });
  return canvas;
}

window.slopHeat = slopHeat;
window.heatColours = heatColours;
window.drawScoreCard = drawScoreCard;
