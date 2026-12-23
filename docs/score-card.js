// Draws the score card people can share, as a 1200 × 675 image.

const CARD_FONT = 'Archivo, Arial, sans-serif';

/** score: 1 to 99. verdict: one sentence. heading and items: what goes on the referee's card. */
async function drawScoreCard({ score, verdict, heading, items }) {
  await Promise.all([600, 800].map(weight => document.fonts.load(`${weight} 40px Archivo`))).catch(() => {});
  const canvas = document.createElement('canvas');
  canvas.width = 1200;
  canvas.height = 675;
  const ctx = canvas.getContext('2d');
  const ink = '#17150e';

  const write = (text, x, y, { size, weight = 800, colour = ink, spacing = -0.02 }) => {
    ctx.font = `${weight} ${size}px ${CARD_FONT}`;
    ctx.letterSpacing = `${size * spacing}px`;
    ctx.fillStyle = colour;
    ctx.fillText(text, x, y);
  };
  const widthOf = (text, size, weight = 800) => {
    ctx.font = `${weight} ${size}px ${CARD_FONT}`;
    ctx.letterSpacing = `${size * -0.02}px`;
    return ctx.measureText(text).width;
  };
  const roundedBox = (x, y, width, height, colour) => {
    ctx.fillStyle = colour;
    ctx.beginPath();
    ctx.roundRect(x, y, width, height, 34);
    ctx.fill();
  };

  ctx.fillStyle = '#ffd60a';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  write(`${score}%`, 44, 286, { size: 290, spacing: -0.06 });
  write('tasteless slop', 56, 372, { size: 74, spacing: -0.04 });

  let line = '';
  let y = 434;
  for (const word of verdict.split(' ')) {
    const longer = line ? `${line} ${word}` : word;
    if (widthOf(longer, 32, 600) > 575) {
      write(line, 58, y, { size: 32, weight: 600 });
      y += 42;
      line = word;
    } else line = longer;
  }
  write(line, 58, y, { size: 32, weight: 600 });

  write('tasteless.igerman.cc', 58, 594, { size: 36 });
  write('Spots clichés. Doesn’t prove a song is AI.', 58, 632, { size: 22, weight: 600, spacing: 0 });

  const [card, text] = score >= 80 ? ['#cf1126', '#fff'] : score >= 50 ? ['#fff394', ink] : ['#fff', ink];
  ctx.translate(914, 338);
  ctx.rotate((3.5 * Math.PI) / 180);
  roundedBox(-236, -262, 500, 552, '#c9a500');
  roundedBox(-250, -276, 500, 552, card);
  write(heading, -210, -216, { size: 28, weight: 600, colour: text });
  items.slice(0, 5).forEach((item, i) => {
    const top = -196 + i * 90;
    let size = 40;
    while (size > 20 && widthOf(item, size) > 420) size -= 1;
    write(item, -210, top + 58, { size, colour: text });
    ctx.globalAlpha = 0.25;
    ctx.fillStyle = text;
    ctx.fillRect(-210, top + 84, 420, 2);
    ctx.globalAlpha = 1;
  });
  return canvas;
}

window.drawScoreCard = drawScoreCard;
