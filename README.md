<div align="center">

<img src="examples/neo.svg" width="100%" alt="matrix-header demo">

# matrix-header

**cmatrix-style animated banners for your GitHub profile.**
One Python file, no dependencies, one SVG out.

</div>

---

## Why

GitHub READMEs don't run JavaScript, but an SVG embedded as an image can still
carry CSS and SMIL animations. `matrix-header` uses that to put a live
digital-rain banner, with your name decoding in the middle, at the top of
your profile.

- **Zero dependencies**: Python 3.9+ standard library only
- **Light**: about 50–80 KB per banner (animated GIFs are often several MB)
- **Sharp**: vector, so it scales to any screen
- **Reproducible**: same `--seed` gives the same banner
- **Accessible**: honours `prefers-reduced-motion`

## Quick start

```bash
git clone https://github.com/thesahbaz/matrix-header.git
cd matrix-header
python3 matrix_header.py --name "YOUR NAME" --subtitle "what you do" -o banner.svg
```

Copy `banner.svg` into your profile repository (the one named after your
username), then add this to its `README.md`:

```html
<img src="banner.svg" width="100%" alt="matrix banner">
```

## Options

| Flag | Default | What it does |
|---|---|---|
| `--name` | `NEO` | Big text in the middle (decodes letter by letter) |
| `--subtitle` | `wake up...` | Line typed under the name |
| `--title` | *(none)* | Terminal title bar text; empty means no bar |
| `--charset` | `ascii` | `ascii`, `katakana`, `binary`, or any custom string |
| `--width` / `--height` | `1000` / `300` | Size in pixels |
| `--font-size` | `15` | Rain character size |
| `--density` | `1.4` | Drops per column |
| `--speed` | `1.0` | Rain speed multiplier |
| `--seed` | random | Fix the randomness |
| `-o`, `--out` | `matrix.svg` | Output file |

```bash
# Japanese half-width katakana, like the film
python3 matrix_header.py --name "42" --subtitle "born to code" --charset katakana

# Binary rain with a terminal title bar
python3 matrix_header.py --name "ADA" --charset binary --title "ada@lab: ~ — cmatrix"
```

> **Note on katakana:** the viewer's device draws the glyphs, so a machine
> without a Japanese font shows boxes. `ascii` is the safe default.

## How it works

- **Rain:** every column holds one or more `<text>` drops. Each drop is drawn
  just above the screen and they all share a single `@keyframes fall`, so
  only the duration and a *negative* delay differ per drop. The negative
  delay is why the screen is already full on the first frame.
- **Decoding name:** each letter is a short stack of random glyphs that
  flash one after another, then the real letter locks in.
- **Typed subtitle:** a clip rectangle grows in discrete steps (SMIL
  `<animate calcMode="discrete">`), followed by a blinking cursor.

## Tip: refresh after regenerating

GitHub caches images. If your profile keeps showing the old banner after
you replace it, rename the file (`banner-v2.svg`) or add `?v=2` to the
`src`.

## Credits

Inspired by [cmatrix](https://github.com/abishekvashok/cmatrix), the terminal
classic originally written by Chris Allegretta.

## License

[MIT](LICENSE)
