"""Record the verified game deployment in the HomeLab project without service changes."""
from pathlib import Path
import datetime,time,shutil,json
root=Path(__file__).resolve().parents[1];home=Path('C:/Users/User/Documents/Codex/HomeLab');started=time.monotonic();stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');logfile=root/'work/logs'/('document-deployment-'+stamp+'.log')
def log(s):
    with logfile.open('a',encoding='utf-8') as f:f.write(datetime.datetime.now(datetime.timezone.utc).isoformat()+' | '+s+'\n')
    print(s,flush=True)
log('START | Script: scripts/document-deployment.py | Purpose: record verified independent game service | Retention: 90 days')
try:
    deployment=json.loads((root/'work/deployment.json').read_text())
    backup=home/'work/backups/game-registration'/stamp;backup.mkdir(parents=True)
    files=['README.txt','docs/SETUP.txt','docs/PLAN.txt','docs/GAMES.txt']
    for name in files:
        p=home/name
        if p.exists():shutil.copy2(p,backup/name.replace('/','_'))
    detail='''WARRIOR KIDS FROM OUTER SPACE — version 0.5 updated 30 November 2026

Play on home Wi-Fi: http://192.168.0.27:8787
Source project: C:/Users/User/OneDrive/Documents/ChatGPT/ForTheKids/warrior-kids
Container: warrior-kids (separate from Home Assistant)
Base: /home/jho/games/warrior-kids
Current release: /home/jho/games/warrior-kids/current
Restart policy: unless-stopped
Limits: 256 MB memory, 0.75 CPU; non-root application, read-only root filesystem.
Port bound only to HomeLab LAN address 192.168.0.27:8787.
No router forwarding, internet tunnel or Home Assistant configuration changes.

The iPads render 3D graphics; the server serves files and coordinates two players.
Includes Earth/Mars/Saturn free flight and three elevated, banked race tracks.
Races have three 4.8 km laps, drift boosts, guardrails and five usable power-ups.
Each lap has only two pickup rows and two turbo/jump pads. Timed tests with
occasional boosts take about 42 seconds per lap / 126 seconds per race.
Gradual catch-up assist helps kids overtake bots and fades away once ahead.
Continuous curve directions and rendered ship/camera smoothing reduce turning jitter.
Large labels and stronger exhaust/sparks explain active race effects.
Two original ElevenLabs instrumental themes and fourteen game effects are bundled.
Music/effects have independent toggles; music has a 35% default volume slider.
Audio unlocks on first tap, ducks during pause and stops when the game is hidden.
Boost is one tap for a full burst, followed by automatic recharge.
A ready chime, banner and glowing button signal a full charge. Extra race pods
while carrying an item and adventure stars refill it; mid-burst refills are saved.
Wormhole rings, speed streaks and extended engine trails accompany the burst.
Approved smooth racing baseline is preserved as GitHub tag v0.3.0.
Adventure has animated glowing powers and pursuing, circling, firing enemy drones.
Visible-viewport control positioning and an independent Home button aid iPad recovery.
Actual iPad Safari performance remains to be checked on the physical devices.
Offline solo installation needs trusted HTTPS; current HTTP URL needs home Wi-Fi
and the server to load. No certificate/trust profile was installed on any device.

VALIDATION
41 automated simulation/server/viewport/audio checks passed in the game project.
Browser verified track rendering, drift boosts, item collection/use, adventure
shooting, shields and enemy projectiles. Gameplay controls fit without overlap
at phone/tablet portrait and landscape sizes; Home exits after resizing.
The exact physical iPad control-loss incident has not been reproduced.
Game health and Home Assistant HTTP checks both passed before/after deployment.

MAINTENANCE
From the game project: python scripts/deploy-homelab.py --check
Build and test with the logged scripts/run.mjs runner before deployment.
Deploy with python scripts/deploy-homelab.py using existing SSH and HLLogon.
Deployment preserves versioned releases/images and rolls back on failed health checks.
Do not rebuild or restart Home Assistant to update this game.
Rollback: use docker compose -p warrior-kids -f <previous-release>/compose.yaml
up -d --no-build, then point current to that release after validation.
Stopping the game: docker compose -p warrior-kids -f
/home/jho/games/warrior-kids/current/compose.yaml stop
Administrator operations use existing sudo authorization; no new privileges.

LOGS
Game: /home/jho/games/warrior-kids/logs (90-day retention)
Deploy: /home/jho/games/warrior-kids/deployment-logs (timestamped history)
Local build/test/deploy: game project work/logs (90-day retention)
Docker stdout: 5 MB x 3 files. START without END means interrupted/incomplete.
'''
    (home/'docs/GAMES.txt').write_text(detail+'\nVerified release: '+deployment['release']+'\n',encoding='utf-8')
    additions={'README.txt':'\ndocs/GAMES.txt          Warrior Kids LAN game hosting, controls, validation and maintenance\n','docs/SETUP.txt':'\n30 NOVEMBER — KIDS GAME\nWarrior Kids deployed as an independent Docker container at http://192.168.0.27:8787.\nHome Assistant configuration unchanged; its HTTP health check passed after deployment.\nSee docs/GAMES.txt for release paths, resource limits, logs and maintenance.\n','docs/PLAN.txt':'\nKIDS GAME — 30 NOVEMBER\nDONE: independent Warrior Kids Docker service deployed and two-player browser play verified.\nNEXT: try on both physical iPads; optionally configure trusted HTTPS for offline solo play.\nSource/deployment workflow and current limitations: docs/GAMES.txt.\n'}
    for name,text in additions.items():
        p=home/name;existing=p.read_text(encoding='utf-8')
        if text.strip() not in existing:p.write_text(existing+text,encoding='utf-8')
    log('HomeLab notes updated; original documents preserved in '+str(backup))
    log('END | Success | Exit code: 0 | Duration seconds: '+str(round(time.monotonic()-started,2)))
except Exception as e:
    log('END | Failure documenting deployment | '+type(e).__name__+' | Exit code: 1 | Duration seconds: '+str(round(time.monotonic()-started,2)));raise
print('Run log: '+str(logfile))
