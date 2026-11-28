# toon — the 12 basic principles of animation in code

toon is a tiny (520 lines), zero-dependency library for motion that feels alive: squash and stretch, anticipation, follow-through, arcs and the rest of the 12 basic principles of animation. It has two halves that work together or alone:

- **`src/toon.css`**: presets you add as classes (`.toon-press`, `.toon-follow`, `.toon-bounce`…) and tune with custom properties.
- **`src/toon.js`**: a Canvas toolkit, `window.Toon`, with one shared clock, easing, tweens, key poses, arcs, squash and stretch, and spring and rope physics.
- **`src/toon.debug.js`** (optional, for development): checks every Canvas API call and explains mistakes, such as `toon.arc: end point must be { x, y } numbers`.

## Quick start

Copy `src/toon.css` and `src/toon.js` into your project. There's nothing to install and no build step.

```html
<link rel="stylesheet" href="toon.css">
<button class="toon-press">Save</button>                 <!-- squashes when pressed -->
<ul class="toon-follow"><li>One</li><li>Two</li></ul>      <!-- items settle in one by one -->

<canvas id="c" style="width:100%; height:300px"></canvas>  <!-- the Canvas half draws here -->
<script src="toon.js"></script>
<script>
  const stage = Toon.createStage('#c');
  let t = 0;
  Toon.tween({ duration: 1000, ease: 'linear', repeat: Infinity, yoyo: true, onUpdate: (v) => (t = v) });
  stage.loop(() => {
    const y = stage.height - 40;   // an arc across the canvas, rebuilt each frame so it follows resizes
    const p = Toon.arc({ x: 40, y }, { x: stage.width - 40, y }, { height: 160 })(t);
    stage.clear(); Toon.drawSolid(stage.ctx, { x: p.x, y: p.y, r: 20 });
  });
</script>
```

## Using toon: which class or function

This section is the whole library at a glance, for people and for AI coding agents working from the installed package
alone. Every class is in `src/toon.css`; every Canvas function, with its options and units, is typed in `src/toon.d.ts`.
The docs also publish this as plain text for agents: `llms.txt` (an index) and `llms-full.txt` (every page) at the
site's root.

**Install:** `npm install toon-principles`, then `import 'toon-principles/toon.css'` and
`import { tween, arc } from 'toon-principles'`. Without a bundler, link `src/toon.css` and load `src/toon.js`, which
sets `window.Toon`.

### Page elements: add a class (`toon.css`)

| I want to… | Use |
|---|---|
| Make a button feel physical | `.toon-press` |
| Give a card or button a wind-up on hover or focus | `.toon-anticipate` |
| Bring a list in item by item | `.toon-follow` on the list (the first 12 children are staggered; set `--toon-i` on later ones) |
| Bring in one element (dialog, toast, card) | `.toon-pop-in` (elastic) or `.toon-settle` (slides in and settles) |
| Feature one item and dim its siblings | `.toon-stage` on the container; add `.is-featured` to a child, or let hover and focus pick it |
| Show that something is idle or loading | `.toon-bob`, `.toon-breathe`, `.toon-sway`, `.toon-blink`, or `.toon-bounce` |
| Send something flying to a target | `.toon-arc` (a parabolic hop; it needs a child element) or `.toon-launch` (pull back, then shoot) |
| Bounce a ball or mascot | `.toon-bounce`, with a `.toon-shadow.toon-bounce-shadow` element under it |
| Draw a shaded sphere or a ground shadow | `.toon-solid` (set `--toon-color`) and `.toon-shadow` |
| Dim everything except a circle | `.toon-spotlight` (set `--toon-spot-x`, `--toon-spot-y`, `--toon-spot-r`) |
| Play a sprite sheet | `.toon-sprite` (set `--toon-frames`, `--toon-fps`, `--toon-frame-w`) |

**Modifiers**, on the same element: `.toon-subtle` and `.toon-exaggerate` (less or more of everything), `.toon-heavy` and
`.toon-light` (slower and stiffer, or faster and squashier), `.toon-loop` and `.toon-yoyo` (repeat a one-shot effect,
or play it back and forth), `.toon-paused`.

**Custom properties**, on the element or on `:root`: `--toon-duration` (`800ms`), `--toon-tempo` (`1`; **higher is
slower**), `--toon-overlap` (`70ms`), `--toon-squash` (`.22`), `--toon-exaggeration` (`1`), `--toon-height` (`140px`),
`--toon-distance` (`240px`), `--toon-color`, `--toon-shadow-color` and `--toon-recede-opacity` (`.75`). The easing
curves are `--toon-ease-in`, `-out`, `-in-out`, `-rise`, `-fall`, `-anticipate`, `-overshoot` and `-elastic`.

### Canvas: call a function (`toon.js`)

| I want to… | Use |
|---|---|
| Set up a canvas (HiDPI, resizing, pausing off screen) | `createStage(canvas)`, then draw in `stage.loop(fn)` |
| Animate a value, or a whole action, in order | `tween({ from, to, duration, ease, onUpdate })` (awaitable), `sequence(...)`, `wait(ms)` |
| Stagger several things | `stagger(items, fn, { each })` |
| Move along a curve | `arc(from, to, { height })` or `path(points)`, read at `t` from 0 to 1; `tangent` for the direction |
| Squash and stretch | `squash(vx, vy)` while moving, `impact(amount)` on contact, drawn with `withSquash(ctx, x, y, transform, draw)` |
| Follow a target with springy lag | `new Spring(value)`: set `target`, call `step(dt)` each frame |
| Draw a tail, rope or hair | `new Chain(count)`, then `update(head, dt)` |
| Play key poses | `poses(keys)` or `samplePoses(keys, p)` |
| Procedural motion (smoke, particles) | `straightAhead(step, { fps })`, `noise(t)`, `wave(t)` |
| Idle life | `breathe(t)`, `blink(t)` |
| Shade a sphere, cast a contact shadow | `drawSolid(ctx, { x, y, r, color })`, `groundShadow(ctx, x, groundY, r, height)` |

### Rules that catch people (and agents) out

- **One `animation` per element.** Two presets that both animate must go on nested elements. Presets use `translate`,
  `scale` and `rotate`, so they never overwrite your own `transform`.
- **Speed runs in opposite directions.** CSS `--toon-tempo: 2` is half speed; JS `Toon.ticker.timeScale = 2` is double speed.
- **Units:** `tween`, `wait`, `poses` and `stagger` take milliseconds; ticker callbacks, `Spring.step` and `Chain.update`
  take seconds; velocities are pixels per second.
- **Reduced motion:** `toon.css` stops its presets when the reader asks for reduced motion. On canvas it's your call:
  check `matchMedia('(prefers-reduced-motion: reduce)')`, and set `Toon.ticker.timeScale = 0` or draw one still frame.
- **Room to move:** `.toon-bounce` and `.toon-arc` travel `--toon-height` upward, so leave that much space above them.
- **Server rendering:** `toon.css` and importing `toon-principles` are safe on the server. Call `createStage`, `tween`
  and the other clock functions only in the browser: in `useEffect`, `onMounted` or `onMount`.
- **Clean up in components:** `stage.destroy()` stops a stage's loops; cancel running tweens too (`handle.cancel()`).
- **Debugging:** load `src/toon.debug.js` after `toon.js` (or import it before `toon.mjs`). Wrong arguments then throw a
  clear message, such as `toon.arc: end point must be { x, y } numbers`, instead of drawing nothing.

## Accessibility

Conformance statement for toon 1.2.1, last reviewed November 28, 2026. The docs site has the same statement on its
Accessibility page, under Reference; keep the two in step.

**The docs site targets WCAG 2.2 level AA and partially conforms.** Every check below passes on each release, but no
manual audit with screen readers has been recorded yet, so this is not a claim of full conformance.

**The library makes no conformance claim of its own.** `toon.css` and `toon.js` animate what you give them; whether
your page conforms depends on how you use them. toon handles some of it for you, and leaves the rest to you:

| WCAG 2.2 | toon does | You do |
| --- | --- | --- |
| 2.3.3 Animation from interactions (AAA) | `toon.css` stops every preset under `prefers-reduced-motion`; `.toon-launch` and `.toon-arc` jump to their end | On canvas, check `matchMedia('(prefers-reduced-motion: reduce)')` and set `Toon.ticker.timeScale = 0` or draw one still frame. `toon.js` doesn't check the setting itself |
| 2.2.2 Pause, stop, hide | `.toon-paused`, `handle.pause()`, `ticker.timeScale = 0`; a paused ticker holds canvas physics still | Add a Pause button to anything that moves for more than 5 seconds: the looping presets (`toon-bounce`, `toon-sway`, `toon-bob`, `toon-blink`, `toon-breathe`, sprites, `.toon-loop`) and canvas loops |
| 2.3.1 Three flashes | No preset changes brightness quickly | Keep sprite sheets and canvas drawings under 3 flashes per second |
| 1.1.1 Non-text content | Nothing: a canvas has no text of its own | Give each canvas `role="img"` and an `aria-label` that says what moves, and a button for any canvas-only action |
| 4.1.3 Status messages | Nothing: animation doesn't announce itself | When an animation shows a change (a toast, a loader finishing), announce it in an `aria-live` region |

**How it's checked.** `npm run verify` runs these on every change, and CI runs them on every pull request and every push to `main`:
- axe (WCAG 2.0, 2.1 and 2.2, A and AA rules) on every docs page in light and dark, including the open search dialog.
- Color contrast of every demo color pair in every style and mode: text at 4.5:1 or more, graphics at 3:1 or more.
- Every docs snippet pasted into a bare page with reduced motion on must not move.
- Every example page that loops forever must have a Pause control that stops all of its motion.
- Page widths of 390px and 320px, with no sideways scrolling.

**Known gaps.**
- No recorded manual test with VoiceOver or NVDA, or of keyboard focus while elements move.
- Contrast is checked after animations finish, not partway through a fade or the dimming in `.toon-stage`.
- A looping snippet copied from the docs has no Pause button of its own; the docs add one around it.

To report a problem, [open an issue](https://github.com/kelseythejackson/toon/issues) with the page, your browser and
any assistive technology you use.

## Documentation

Everything else (how to use each preset and function, live demos and runnable recipes) is in the docs site in `site/`:

| Page | For |
|---|---|
| **Install** | npm, CDN or download, a one-class check that it works, and the files you get |
| **Your first animation** | A bouncing ball in CSS and a thrown ball on a canvas, with live results |
| **Guides** | Using toon with frameworks, timing and units, composing and debugging, browser support |
| **Find an effect** | "I want to…" → the class or function to use |
| **HTML** | One class on an ordinary element: button, card, list, dialog, toast, tabs, loader… |
| **Recipes** | Scripted canvas effects with `toon.js`: a character jump, a throw along a path, reduced motion |
| **The 12 principles** | One page per principle: live demo, CSS, Canvas, tuning tips |
| **CSS API / Canvas API** | Every class, custom property, function and option, including *Errors and debugging* |
| **Accessibility** | The conformance statement: what toon does, what it leaves to you, how it's checked, known gaps |

Read it at **https://kelseythejackson.github.io/toon/**, or run it locally (see [`CONTRIBUTING.md`](CONTRIBUTING.md)). The page sources are in `site/src/content/docs/`.

The demos are plain HTML files in `examples/` (`01-squash-and-stretch.html` … `12-appeal.html`, plus `recipes/`, `start/` and `html/`). They load the library by relative path, so they also open straight from disk.

```
toon/
├── src/          toon.css · toon.js · toon.mjs (ES module wrapper) · toon.debug.js
├── examples/     12 principle demos, recipes/, start/, html/ (everyday elements), demo theme (demo.css, demo-theme.js, cast.js)
├── site/         the docs site (Astro Starlight)
├── brand/        the cast and logo SVGs
├── docs/audits/  UX and content audits (with their decisions and status)
└── scripts/      checks
```

## Contributing

To work on toon itself (run the docs site and the checks, change the demos, deploy the docs or publish a release), see
[`CONTRIBUTING.md`](CONTRIBUTING.md).

## Browser support

Chrome and Edge 116+, Firefox 128+ and Safari 17.2+. The JavaScript is ES2020.
