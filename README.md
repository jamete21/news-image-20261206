# The World in One Day — 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/jamete21/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/jamete21/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

A one-page newspaper front page that sums up Sunday, 6 December 2026 in
three verified world stories. The page is drawn entirely by `main.py`
using only the Python standard library: a hand-made 5x7 bitmap font, a
pixel canvas, and a hand-rolled PNG encoder. No images are loaded, no
network is used, and no randomness or clock is involved, so every run
produces byte-identical output — the digest is asserted inside `main.py`
and must match `ab24470e464a601b19a294752275b5ca47db829aa517305254a888b10962e085`.

## The three stories

1. **MH370 search resumes** — after more than 12 years, the hunt for
   Malaysia Airlines flight MH370 is back on; Ocean Infinity will scan
   15,000 sq km of the southern Indian Ocean, paid $70m only if the
   wreck is found. (Reuters)
2. **Mine attack halts Reko Diq** — Barrick suspended all work at its
   Reko Diq copper-gold project in Pakistan after militants killed
   eight hostages, including one Australian and two South Africans.
   (NPR / Associated Press)
3. **Bank of Japan set to hike rates** — the Bank of Japan told the
   government it plans to lift its policy rate to 1.5% from 1.25% at
   its December 17–18 meeting. (Kyodo via Reuters)

## Run it

```sh
python3 main.py
# writes entry.png (1024x1024) to MAKEFUN_OUTPUT_DIR, or next to main.py
```

## Verify determinism

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out-a python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/out-b python3 main.py
sha256sum /tmp/out-a/entry.png /tmp/out-b/entry.png
```

Both digests must match the one asserted inside `main.py`.

## License

MIT — see `LICENSE`.
