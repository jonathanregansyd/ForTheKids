# ForTheKids project rules

## GitHub and the approved baseline

- The existing canonical repository is https://github.com/jonathanregansyd/ForTheKids (origin: https://github.com/jonathanregansyd/ForTheKids.git). Its established branch is master.
- Use this repository for commits and pushes. If a checkout lacks its remote/history, inspect the canonical repository and connect it while preserving local work and existing remote games. Do not infer that a missing local remote means no GitHub repository exists, and do not create a replacement repository.
- Warrior Kids v0.3.0 is the user-approved smooth racing baseline. Preserve the v0.3.0 tag and make later changes as new commits. Do not force-push or rewrite the baseline.
- Keep the existing falling-sand game. Warrior Kids remains in warrior-kids/ to preserve its tested development and HomeLab deployment paths.

## Verification and logs

- For Warrior Kids gameplay changes, use the logged runner: node scripts/run.mjs build and node scripts/run.mjs test from warrior-kids/. Check relevant browser behavior before deploying.
- Every agent-created, modified or executed script must keep a durable human-readable START/END run log with purpose, path, timezone-aware timestamps, status, duration and exit code. Log failed steps safely. Keep histories under work/logs or the game's work/logs with 90-day retention; never commit logs, caches, backups, dependency folders, credentials or generated build packages.
- Follow the user's global ElevenLabs rules for audio. Read ElevanLabs from the process, Windows user, then machine environment; never display, save or commit the key.
