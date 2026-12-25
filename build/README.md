# How these images are made

GitHub shows README images without scripts or web fonts, so the type is turned into shapes and the motion is CSS inside each SVG.

- `signal.mjs` draws the contribution waveform. A GitHub Action runs it daily. No dependencies.
- `hero.py` draws the hero, the numbers and the buttons. `glyphs.py` exports the letters `signal.mjs` uses. Both need `pip install fonttools uharfbuzz` and two fonts from Google Fonts in `build/fonts/`: `VendSans.ttf` and `GeistMono.ttf`.

Type: Vend Sans and Geist Mono (SIL Open Font License). Icons: Lucide (ISC).

`python products.py` draws the two tool cards. Give it the plugin folders too and it redraws their headers and icons.
