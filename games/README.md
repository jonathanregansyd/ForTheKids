# Games

Each child-friendly mini-game lives in its own folder and should have a clear entry point, normally `index.html`. Keep game state and assets local to the game unless a utility is intentionally promoted into `shared/`.

Recommended game folder shape:

```text
games/<game-name>/
├── index.html
├── assets/       # Optional local images, sounds, or fonts
├── src/          # Optional modules when one file becomes too large
└── README.md     # Optional controls and learning goals
```

