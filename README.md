# ForTheKids

ForTheKids is a collection of small, playful games designed for children. Games are built to work from a browser first, with interaction patterns that translate cleanly to touch devices, Android tablets, and desktop PCs.

## Repository layout

```text
ForTheKids/
├── games/                         # One self-contained folder per mini-game
│   └── falling-sand-physics/
│       └── index.html             # Standalone game: HTML, CSS, and JavaScript
├── shared/                        # Future reusable UI, input, audio, and accessibility assets
├── docs/                          # Product and technical notes
└── README.md
```

## Games

Open [`games/falling-sand-physics/index.html`](games/falling-sand-physics/index.html) directly in a modern browser. It is dependency-free and includes touch-friendly pointer input, responsive controls, pause support, scalable play areas, and several interactive materials.

### Warrior Kids from Outer Space

The 3D spaceship game lives in [warrior-kids/](warrior-kids/README.txt). It includes free-flight adventures, three elevated race tracks, two-player LAN sessions and touch controls. Build with Node 22 or newer before serving; it does not run by opening its source HTML directly.

From warrior-kids/: run node scripts/run.mjs install, node scripts/run.mjs build, node scripts/run.mjs test, then node server.mjs. Open http://localhost:8787.

**Approved baseline: v0.3.0.** The user confirmed smooth racing on iPad. Three laps take about two minutes, with bot catch-up assistance, clearer effects and fewer pickup strips. See [baseline notes](docs/warrior-kids-baseline.txt).

## Cross-device conventions

- Use Pointer Events so mouse, stylus, and touch share one input path.
- Keep interactive targets large enough for children using tablets.
- Avoid hover-only interactions and keyboard-only requirements.
- Keep each game independently playable and easy to host as a static site.
- Prefer vanilla web APIs or small, local modules before adding dependencies.
- Design for responsive layouts from the start, with desktop and tablet testing in mind.

## Adding a game

Create a new folder under `games/` with its own `index.html` and optional local `README.md`, assets, or modules. A game should not depend on another game's private files; reusable pieces belong under `shared/` once a pattern is proven in more than one game.

