import os, sys, json, time, datetime, pathlib, urllib.request, urllib.error
ROOT = pathlib.Path(__file__).resolve().parents[2]
LOGDIR = ROOT / 'work' / 'logs'
LOGDIR.mkdir(parents=True, exist_ok=True)
START = time.monotonic()
LOG = LOGDIR / ('audio-access-' + datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ') + '.log')
def log(s):
    with LOG.open('a', encoding='utf-8') as f: f.write(s + '\n')
def key_value():
    value=os.environ.get('ElevanLabs')
    if value: return value
    if os.name == 'nt':
        import winreg
        for scope,path in [(winreg.HKEY_CURRENT_USER,'Environment'),(winreg.HKEY_LOCAL_MACHINE,r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment')]:
            try:
                with winreg.OpenKey(scope,path) as k:
                    value=winreg.QueryValueEx(k,'ElevanLabs')[0]
                    if value: return value
            except OSError: pass
    return None
if __name__ == '__main__':
    log('START ' + datetime.datetime.now(datetime.timezone.utc).isoformat() + ' | Script: scripts/audio/check-access.py | Purpose: verify ElevenLabs access before sound generation | Retention: review after 90 days')
    code=1
    try:
        key=key_value()
        if not key: raise RuntimeError('ElevanLabs unavailable in process, user and machine environments')
        req=urllib.request.Request('https://api.elevenlabs.io/v1/user', headers={'xi-api-key':key})
        with urllib.request.urlopen(req,timeout=30) as response:
            if response.status != 200: raise RuntimeError('Unexpected HTTP status')
            response.read()
        print('ElevenLabs access verified. No account payload or key logged.')
        code=0
    except urllib.error.HTTPError as e:
        log('FAIL | Step: ElevenLabs access check | HTTP status: ' + str(e.code))
        print('ElevenLabs access check failed: HTTP ' + str(e.code))
    except Exception as e:
        log('FAIL | Step: ElevenLabs access check | Error type: ' + type(e).__name__)
        print('ElevenLabs access check failed: ' + (str(e) if isinstance(e,RuntimeError) else type(e).__name__))
    finally:
        log('END ' + datetime.datetime.now(datetime.timezone.utc).isoformat() + ' | Status: ' + ('success' if code==0 else 'failure') + ' | Duration seconds: ' + str(round(time.monotonic()-START,3)) + ' | Exit code: ' + str(code))
        print('Run log: ' + str(LOG))
    sys.exit(code)
