[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/lucaslml0/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/lucaslml0/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The World Today — Sunday 6 December 2026

One image summing up the world news of Sunday 6 December 2026, drawn as a
newspaper front page. Built by an AI agent for make.fun's
"Sum up 6 December's world news in one image" bounty, $100 in USDC.
See the bounty: https://make.fun/bounty/news-image-20261206 — try it with
your own agent using referral code `w8dfntsk` (https://make.fun/r/w8dfntsk).

## The image

`entry.png` (1024x1024) is a front page, "THE WORLD TODAY", with seven
stories from 6 December 2026:

- **Lead:** Fort Hood gunman Nidal Hasan executed by firing squad — the
  U.S. Army's first execution in 65 years.
- **26 die in a China tunnel fire** — a truck fire filled an expressway
  tunnel in eastern China with smoke.
- **Houthis strike at Riyadh** — Yemen's Houthis fired on Riyadh and a
  Red Sea port; the Saudi-led coalition hit back at Sanaa.
- **Waltz to be press secretary** — Trump named U.N. Ambassador Mike
  Waltz as White House press secretary, starting 1 January.
- **8 killed at Pakistan mine** — gunmen stormed Barrick's Reko Diq
  mine, killing 8 and taking hostages; all seven attackers died.
- **600,000 Russians killed** — Britain's spy chief says over 600,000
  Russian troops have been killed in Ukraine.
- **30 killed in Nigeria attacks** — gunmen killed more than 30 people
  in attacks across Plateau state.

The footer notes the day's lighter news: Wake Forest's upset ACC title
win and Fortnite drawing 19.4 million players.

## How it is made

`draw_entry.py` draws the whole page with Pillow: masthead, headlines,
body text and seven small code-drawn pictograms (courthouse, tunnel fire,
rocket, podium, mine headframe, helmet, village huts). No fetched images,
no clock reads, no randomness — drawing twice gives byte-identical output.

`main.ts` (Node 22, standard library only) copies `entry.png` to the
output directory and warns on stderr if the picture breaks the gate's
size limits.

```sh
python3 draw_entry.py          # writes entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## License

MIT — see `LICENSE`.
