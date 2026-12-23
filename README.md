# Tasteless

**AI music takes three clicks to make and zero skill from its creators. Here's how real data maps their lack of taste.**

Tasteless reads the lyrics people post from Suno, Udio, Riffusion and other AI music makers, compares them with human lyrics, and names the clichés. Then it looks at how far they have spread through Spotify and YouTube Music.

It's a serious look at data and a joke at the expense of anyone who thinks clicking three buttons is songwriting.

Open [`docs/index.html`](docs/index.html) in a browser to see the page. It works offline, apart from the font.

## What it found

- **Is ChatGPT tasteless patient zero?** In 2022, about 32 in every 100,000 Spotify releases had a track with a title like "Echoes of…" or "Whispers in…". The rise starts right after ChatGPT launched. By late 2024 it was 818.
- **It's piling up at the bottom.** Among artists with under 1,000 followers, 18% of songs released in late 2025 get a red card, up from 2% in early 2023. For artists with over 100,000 followers it went from 1% to 2%.
- **Hits remain mostly human.** 3 of 1,118 popular songs from 2024 and 2025 got a red card.
- **New models, same slops.** About half of posted Suno songs get a red card from v3 to v5.5. The clichés changed; the rate didn't.
- **"The room goes still"** was posted by 50 Suno accounts in 2026. It's in none of 1,090,129 human lyrics.

## Two ways to measure slop

**The red card** counts different flagged words in a song's first 150. Seven is a yellow card and ten is a red. About 2% of human songs from 1960 to 2021 get a red.

**The slop score** is what the checker on the page shows. It weighs about 2,000 words, phrases, rhymes and turns, some as signs of slop and some as signs of a human. It's set so that 1 in 20 human songs scores 50% or more. On songs it never saw:

| Songs | Scoring 50% or more |
|---|---|
| Humans, up to 2022 | 5% |
| Hit songs, 2024–25 | 3% |
| Suno, 2024 to 2026 | 71–77% |
| Udio, Riffusion, Music Arena (platforms it never trained on) | 80–86% |

**Neither proves a song is AI.** They judge style, and humans write clichés too. Small rock and metal acts were getting red cards 7% of the time before AI existed. Don't use this to accuse anyone.

[METHOD.md](METHOD.md) explains how all of it works and where it's weak.

## Use the lists

- [`data/tasteless-red-flags.csv`](data/tasteless-red-flags.csv): flagged words, phrases and rhymes, by era, with rates in Suno and human songs
- [`data/tasteless-slop-indicators.csv`](data/tasteless-slop-indicators.csv): every sign the slop score uses, with its weight
- [`results/`](results): every total behind every chart

## Quote it

Credit "Tasteless by German S., data as of 23 December 2026" and link to https://tasteless.igerman.cc. The "Cite this repository" button on GitHub gives you a full reference. Please don't quote a score as proof that a song is AI.

## Change the page

The page is plain HTML, CSS and JavaScript in `docs/`, so you can edit a file and refresh. GitHub Pages serves that folder as it is. Before you push a change, run the command below. It also updates the `?v=` marks in `index.html`, which stop browsers from mixing new files with old cached ones.

- `index.html`: the words
- `style.css`: the look
- `app.js`: charts, lists and the checker's display
- `checker.js`: the slop score
- `generator.js`: the slop generator, which fills common AI sentence moulds with words, phrases and rhymes from `data.js`
- `score-card.js`: the image people can share
- `data.js`: the numbers, written from `results/` by this command, which needs Python 3.11 or later and no downloads:

```bash
python -m tasteless.build_page
```

Check the code style with:

```bash
npm install && npm run lint
```

`npm run fix` corrects most of what it finds.

The image that Discord and social media show with a link is `docs/embed.png`. To change it, edit `tools/embed.html` and run `npm run embed`.

## Run the tests

```bash
python tests/test_claims.py
```

```bash
npm install && npx playwright install chromium && npm test
```

The first checks the numbers in the page's text against `results/`. The second opens the page in a browser, tries to cheat the checker and looks for broken layouts.

## Reproduce it from the raw data

You'll need about 40 GB of disk, 16 GB of memory and a few hours. No audio is downloaded.

```bash
pip install -r requirements.txt
```

```bash
python -m tasteless.run fetch
```

```bash
python -m tasteless.run analyse
```

```bash
python -m tasteless.run score
```

[REPRODUCING.md](REPRODUCING.md) covers what to expect and how close a rerun gets. [DATA.md](DATA.md) lists every dataset. No lyrics are stored here, because they belong to the people who wrote them.

## Licence

[Tasteless Public Awareness License](LICENSE). Use it, change it, share it, publish with it, for free. Three things are off limits:

- **AI companies and models:** no training on it, no tuning against it, no using it as a benchmark or evaluation.
- **Hiding generated music:** labels, distributors and anyone else may not use it to disguise AI songs.
- **Accusing people:** a score isn't proof.

This is for public awareness. It isn't another metric to game. Because the licence rules out some uses, it's source-available and not "open source" as the Open Source Initiative defines it.
