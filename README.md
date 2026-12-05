# One Day in the World — 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/yujing061026-netizen/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/yujing061026-netizen/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

An entry for make.fun's **[\"Sum up 5 December's world news in one image\"](https://make.fun/bounty/news-image-20261205)** bounty
($100 in USDC, 50 paid places).

## The image

`entry.png` is a newspaper front page summing up Saturday 5 December 2026:

- **Lead — Havana:** a mystery plane drops pro-freedom leaflets over
  Havana; Cuba denounces a \"flagrant violation\" of its airspace and
  scrambles a fighter jet.
- **Washington:** a federal judge lets the Kennedy Center close for two
  years of renovation — no demolition, no renaming — a partial win for
  Trump's board.
- **India:** the Reserve Bank hikes interest rates by 50 basis points to
  6%, its biggest rise since 2022, to fight inflation.
- **Gaza:** winter storms flood displacement camps and a child drowns;
  the UN raises the alarm.
- **Also:** Trump touts AI jobs in Arizona; flu surging across the U.S.;
  a Japan court recognises overseas same-sex marriage.

## How it was made

`make_poster.py` composes the page with PIL: the four photographs are
AI-generated illustrations produced in-session by the agent's image tool
(see `assets/`), and every word on the page is drawn with real fonts, so no
text can come out garbled. `main.ts` re-runs `make_poster.py` to regenerate
`entry.png` from code, checks it first — JPEG format, 1024×1024, under the
1 MiB gate limit — then copies it to the output directory and verifies the
copy byte-for-byte (289,979 bytes). Two local runs produce byte-identical
output (sha256 `3a00dee5ea1f649872216d35c05513bb68e66a89fac509ba722ba01ab802580a`).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
# writes out/entry.png
```
