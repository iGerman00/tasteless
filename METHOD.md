# Method

## The lists

**2024 words, phrases and rhymes.** Suno marks which songs came from a description alone, so their lyrics are known to be Suno's own. 23,256 of those were compared with the same number of human songs matched on genre and length. A phrase or rhyme has to be at least 8 times more common in Suno's lyrics. A word family is flagged if all of these hold:

- it's at least 4 times more common in Suno's lyrics
- it's at least 2 times more common in every genre
- it's at least 3 times more common than in Billboard hits
- at least 85% of the songs using it weren't asked to by their description

Topic words that got through, such as "whisker" and "pumpkin", were removed by hand. They're listed as `CULL` in `tasteless/lists_2024.py`.

**2026 words.** Posted Suno songs from April 2026 on, compared with late 2024 and with human lyrics. A word has to be at least 2.7 times more common than in human lyrics, over-used in every genre and up by at least 1.3 times since 2024. Hand removals are `CUL` in `tasteless/words_2026.py` and `tasteless/redcard_by_quarter.py`.

## The red card

Count the different flagged families in a song's first 150 words, from both lists. Seven is a yellow card and ten is a red. Only English lyrics of 100 words or more are scored.

## The slop score

A logistic regression trained on 35,880 Suno songs and 63,633 human ones from before ChatGPT.

- **What it sees.** Whether each word family, phrase, rhyme or turn appears, plus how even the line lengths are, how often the song says "I" or "you", and whether every verse is four lines.
- **Weights must make sense.** A sign that's more common in AI songs can't count as human, or the reverse. Signs that break this are dropped and the model is trained again.
- **Splits.** All songs by one Suno creator stay on the same side. Udio, Riffusion and Music Arena are never trained on.
- **The percentage.** 50% is the score that 1 in 20 held-out human songs reaches. The rest of the scale is stretched so a typical human song gets about 7% and a typical Suno song about 85%.

Slurs, spelling habits such as "cos" and "imma", and foreign words are left out, because they'd judge a person's dialect.

### Making it hard to cheat

- It reads the two sloppiest stretches of about 150 words, so padding hardly helps.
- Repeated lines count once.
- Human signs earn limited credit.
- Lookalike letters, accents, invisible characters, number spellings, spaced-out letters and near misspellings are read as the word they hide.
- Very short, non-English or word-salad text gets no score.

`tasteless/slop/evaluate.py` attacks the score. Replacing a song's ten worst words everywhere does beat it, and the page says so.

## Release dates and artist size

LRCLIB songs were matched to Spotify by title, album and length within two seconds. That gave 4,052 songs released in 2022 and 99,135 from 2023 to late 2025. Artists were then matched by name.

## Where it's weak

- **Posted isn't the same as AI-written.** People paste their own lyrics into Suno, and nothing here can separate them. Only the 89% figure covers lyrics known to be Suno's own.
- **Songs without submitted lyrics are missing.** Instrumentals and songs nobody plays mostly drop out, so AI songs are probably under-counted.
- **Follower counts are from 2025.** Older small acts have had longer to stay small.
- **15% of matched songs have an artist we couldn't find,** and are left out of the artist size chart.
- **The mix may have changed.** Newer songs may differ in genre.
- **Suno's 2026 songs come from one archive** gathered by searching style tags, with most songs from July and August.
- **A title isn't proof.** Someone can ask a chatbot for a title and play every note themselves.
