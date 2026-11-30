from pathlib import Path
import datetime,time,urllib.request,json,re,hashlib
root=Path(__file__).resolve().parents[1];start=time.monotonic();log=root/'work/logs'/('runtime-audit-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.log')
def record(s):
 with log.open('a',encoding='utf-8') as f:f.write(datetime.datetime.now(datetime.timezone.utc).isoformat()+' | '+s+'\n')
 print(s,flush=True)
record('START | Script: scripts/audit-runtime.py | Purpose: prove active HomeLab client matches local release')
code=1
try:
 live=urllib.request.urlopen('http://192.168.0.27:8787/',timeout=10).read();local=(root/'dist/index.html').read_bytes()
 record('Live HTML equals local built HTML: '+str(live==local))
 if live!=local:raise RuntimeError('Live HTML does not match local build')
 scripts=re.findall(rb'src="(/assets/[^"]+\.js)"',live)
 for p in scripts:
  remote=urllib.request.urlopen('http://192.168.0.27:8787'+p.decode(),timeout=10).read();expected=(root/'dist'/p.decode().lstrip('/')).read_bytes()
  record('Client '+p.decode()+' | SHA256 '+hashlib.sha256(remote).hexdigest()+' | matches local: '+str(remote==expected))
  credits=json.loads((root/'dist/audio/credits.json').read_text())
 for entry in credits.get('music',[])+credits.get('sounds',[]):
  name=entry['file'];remote=urllib.request.urlopen('http://192.168.0.27:8787/audio/'+name,timeout=10).read();expected=(root/'dist/audio'/name).read_bytes()
  if remote!=expected:raise RuntimeError('Live audio mismatch: '+name)
  record('Audio '+name+' | Bytes: '+str(len(remote))+' | matches local: True')
 record('Health: '+urllib.request.urlopen('http://192.168.0.27:8787/health',timeout=5).read().decode());code=0
except Exception as e:record('Failure: '+type(e).__name__+' '+str(e)[:200])
finally:record('END | '+('Success' if code==0 else 'Failure')+' | Exit code: '+str(code)+' | Duration seconds: '+str(round(time.monotonic()-start,2)))
raise SystemExit(code)
