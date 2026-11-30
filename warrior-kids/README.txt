WARRIOR KIDS FROM OUTER SPACE — version 0.5 — one-tap warp boost

PLAY ON THE HOME NETWORK
Open http://192.168.0.27:8787 in Safari on each iPad.
Landscape is recommended. Safari > Share > Add to Home Screen gives it an icon.
Choose a planet, then Space adventure or Star races.
For two players, use Play Together on both devices: Start on one, Join on the other.
The race leader presses Start Race when both players have joined.

CONTROLS
Left touch stick: turn, climb and dive. Races steer across a banked 3D track; the ship follows its hills and bends.
Fire: hold to shoot. Aiming assistance helps with nearby targets.
Boost: tap once to spend a full charge on a 3.3-second race / 3.7-second adventure burst.
It refills automatically after the burst (5 seconds in races, 5.6 in adventure).
A special chime, READY banner and glowing button announce when you can tap again.
Extra race pods while carrying an item refill boost; adventure stars refill it too.
A refill collected during a burst is saved for the next tap once that burst ends.
Brake: hold to slow to a stop.
Drift: hold while turning, then release when charged for a turbo boost.
Power: collect a glowing pod, then tap to use your race item or adventure supernova.
Home: always available at the top right to leave the game.
Keyboard: WASD/arrows steer; Space fires; tap Shift boosts; B brakes; Ctrl drifts; E uses a power; Escape pauses.
Settings: three ship colours, separate sound-effects and music toggles, music volume,
automatic shooting and graphics quality. Music starts after your first tap.
The adventure theme plays on the title screen and in free flight; the energetic
race theme takes over during races. Pausing lowers music; hiding the game stops audio.

INCLUDED
Full 3D chase-camera flight, Earth/Mars/Saturn maps, asteroids and enemy drones,
animated glowing powers, pursuing and firing drones, shared mission progress, quick respawns,
three-lap races with two computer opponents in solo mode, and two-player LAN play.
Planet textures, ships and effects are generated locally; no external runtime CDN.
Two instrumental music loops and fourteen sound effects were generated with ElevenLabs.
Music: Starlight Speedway (races) and Little Star Explorers (menu/adventure).
New effects: boost, drift ready, power activation, shield, bump, lap, finish,
countdown, launch, warp entry and boost ready. Existing laser, asteroid and pickup sounds remain.
Loops are compressed stereo MP3, normalized to -22 LUFS with softened loop joins;
effects have a -13 dBFS peak ceiling. Music defaults to 35% volume.
See public/audio/credits.json for generation and processing metadata.

CURRENT LIMITS
Actual iPad hardware and Safari have not yet been tested; browser checks used tablet
and phone viewport sizes. Device model numbers are still unknown.
The LAN address uses HTTP. A trusted HTTPS address is required to install the
service worker for offline solo play on iPad. No certificate profile, public tunnel,
router forwarding or public hosting was configured.
Offline caching code precaches all built assets when served over trusted HTTPS.
A Home Screen icon alone does not make the HTTP version available offline.
Solo runs entirely on the device after loading; multiplayer needs the server.
Three distinct race tracks: Earth Cloudline Circuit, Mars Canyon Comet, Saturn Ring Rapids.
Races include hills, banked corners, drift boosts, guardrails, turbo/jump pads,
rocket rush, bubble shields, rainbow stars, bubble waves and space jelly.
Each course is 4.8 km with three laps: timed tests using occasional boosts average
42 seconds per lap and 2 minutes 6 seconds per race (driving and powers vary this).
Only two pickup rows and two turbo/jump pads appear per lap, down from twelve groups.
Kids receive gradual catch-up assistance when a bot is ahead; it fades away once
they lead the bots. No catch-up advantage is granted against another human.
Race turning and camera targets are smoothed. A boost tap runs to completion; holding
or repeated network packets cannot restart it. Brake still overrides forward speed.
Flowing cyan/violet wormhole rings, speed streaks and long engine trails mark a burst.
Large effect labels explain drift charge/release, turbo, catch-up, shields and rockets.
Adventure powers include shields, triple lasers, star magnets, rockets and supernovas.
Leaving a session removes that player. Rejoin a waiting race or start a new race.
Multiplayer pause parks your ship while the other player continues.

DEVELOPMENT (Node 22 or newer)
node scripts/run.mjs install
node scripts/run.mjs build
node scripts/run.mjs test
node server.mjs
Then open http://127.0.0.1:8787.
For source changes with live reload: run server.mjs for multiplayer and
node scripts/run.mjs dev in a second terminal; open http://127.0.0.1:5173.

DEPLOYMENT
python scripts/deploy-homelab.py --check
python scripts/deploy-homelab.py
The deploy helper uses HomeLab's existing strict SSH configuration and HLLogon
credential lookup in process/User/Machine order. No secret is saved in this project.
It builds a separate Docker container with limited CPU/memory and checks the game
and Home Assistant before considering deployment successful.
Remote base: /home/jho/games/warrior-kids
Current release symlink: /home/jho/games/warrior-kids/current
Container: warrior-kids; port: 192.168.0.27:8787; restart: unless-stopped.
A previous release and image are kept for rollback. The deploy script automatically
restores the previous container if the new release fails its health checks.
No Home Assistant configuration is edited by deployment.

LOGS
Build, test, audio and deployment histories: work/logs (90-day retention).
Server histories: work/logs locally; /home/jho/games/warrior-kids/logs remotely.
Remote deployment histories: /home/jho/games/warrior-kids/deployment-logs.
Each runner logs START before work, END with timestamps, status, duration and exit code.
A START without END indicates interruption, not successful completion.
Browser game sessions retain the most recent 30 lifecycle records in localStorage
under wk-run-history. No credentials or player payloads are recorded.
Docker stdout rotates at 5 MB with three files. No control is claimed over unrelated
scripts run internally by applications or the operating system.

VALIDATION
41 automated checks cover 3D flight, elevated track geometry, guardrails, continuous track directions, tap bursts, automatic and pickup refills, drift boosts,
countdowns/laps, catch-up assist against bots, two-minute pacing, sparse strips, race items and shields, jump pads, aiming, pursuing/firing drones,
friendly fire, adventure powers, input bounds, AI completion on every course,
production serving, multiplayer synchronization, visible viewport calculations,
independent music/effects controls, loading races, loop switching, visibility,
cue transitions, real-browser fetch binding and audio asset packaging.
Boost-specific browser QA: one tap, automatic recharge and READY banner in both
modes, pickup refill in races, wormhole effect and phone/tablet control bounds.
Browser QA verified tracks, drift boost activation, item collection/use, adventure fire,
visible shields and enemy projectiles, and Home exit. Controls fit without overlapping
at 320x568, 768x1024 and 1024x640; also checked 390x844 and 844x390.
No browser console errors observed. The reported physical iPad failure was not
reproduced exactly: viewport anchoring, gesture suppression and an independent Home
button protect against controls moving outside the visible area. Recheck on the iPad.

AUDIO MAINTENANCE
Existing assets are bundled; no audio API calls are made by the game or server.
Only regenerate audio when requested: scripts/audio/generate-soundtrack.py uses
the existing ElevanLabs credential and preserves validated outputs on rerun.
For local conversion: python -m pip install --target work/tools imageio-ffmpeg==0.8.2
Run generation from warrior-kids/: python scripts/audio/generate-soundtrack.py
Generation sources and converter stay in ignored work/; logs in work/logs.
Approved gameplay baseline remains tagged v0.3.0 in GitHub.
