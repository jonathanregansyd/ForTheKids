# Technical direction

ForTheKids uses a static-web-first architecture:

1. Every game can run by opening its `index.html` directly or serving the repository with any static file server.
2. Pointer Events are the common input layer for mouse, touch, and stylus.
3. Games should avoid assumptions about viewport size, hover, or physical keyboard input.
4. Shared code stays local until repeated patterns justify promotion to `shared/`.
5. This structure leaves room for a later Android wrapper, such as a WebView-based shell or a Capacitor-style packaging layer, without changing each game's entry point.

The first game intentionally remains a single self-contained HTML file so it can be shared with children and tested without an install step.


Warrior Kids is an existing built-game exception to the direct-file convention: it lives in warrior-kids/, uses Three.js bundled by Vite, and has an optional Node/WebSocket server for two-player LAN play. Preserve its established paths; see warrior-kids/README.txt.
