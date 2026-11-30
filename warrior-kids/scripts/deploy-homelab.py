"""Deploy only the Warrior Kids game to the already connected HomeLab server.
All operations have timestamped durable logs; credentials stay in process memory.
"""
from pathlib import Path
import datetime, time, os, sys, json, shlex, subprocess, tarfile, importlib.util, urllib.request, traceback
ROOT=Path(__file__).resolve().parents[1]
HOMELAB=Path('C:/Users/User/Documents/Codex/HomeLab')
LOGS=ROOT/'work/logs';LOGS.mkdir(parents=True,exist_ok=True)
START=time.monotonic();STAMP=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
LOG=LOGS/('deploy-'+STAMP+'.log')
SECRET=None
STEP='initialization'
def log(text):
    if SECRET:text=text.replace(SECRET,'[REDACTED]')
    line=datetime.datetime.now(datetime.timezone.utc).isoformat()+' | '+text
    with LOG.open('a',encoding='utf-8') as f:f.write(line+'\n')
    print(line,flush=True)
def run(step,args,data=None,timeout=45):
    global STEP
    STEP=step;log('STEP '+step)
    result=subprocess.run(args,input=data,text=True,capture_output=True,timeout=timeout)
    for output in (result.stdout,result.stderr):
        if output.strip():log(output.strip())
    log('STEP END '+step+' | Child exit code: '+str(result.returncode))
    if result.returncode:raise RuntimeError('Child failed at '+step+' with exit code '+str(result.returncode))
    return result.stdout
log('START | Script: scripts/deploy-homelab.py | Purpose: deploy independent LAN game container | Retention: 90 days')
exit_code=1
try:
    for old in LOGS.glob('deploy-*.log'):
        if time.time()-old.stat().st_mtime>90*86400:old.unlink()
    spec=importlib.util.spec_from_file_location('homelab',HOMELAB/'tools/homelab.py');helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    ssh=helper.ssh_args()
    run('verify HomeLab status',[sys.executable,str(HOMELAB/'tools/homelab.py'),'status'])
    if '--check' in sys.argv:
        exit_code=0
    else:
        SECRET,source=helper.read_secret('HLLogon')
        if not SECRET:raise RuntimeError('HLLogon is unavailable; deployment needs existing administrator access.')
        run('verify existing sudo access',ssh+["sudo -S -p '' true"],SECRET+'\n')
        base='/home/jho/games/warrior-kids';release=base+'/releases/'+STAMP
        prep='from pathlib import Path; p=Path('+repr(release)+'); p.mkdir(parents=True,exist_ok=False); Path('+repr(base+'/logs')+').mkdir(parents=True,exist_ok=True); print("Release directory prepared")'
        run('prepare separate game release',ssh+['python3 -c '+shlex.quote(prep)])
        archive=ROOT/'work'/('warrior-kids-'+STAMP+'.tar.gz')
        with tarfile.open(archive,'w:gz') as tar:
            for name in ['package.json','package-lock.json','server.mjs','Dockerfile','.dockerignore','src/simulation.js','src/tracks.js','src/powerups.js','dist']:
                tar.add(ROOT/name,arcname=name)
            import io
            compose=(ROOT/'compose.yaml').read_text().replace('warrior-kids:local','warrior-kids:'+STAMP)
            info=tarfile.TarInfo('compose.yaml');body=compose.encode();info.size=len(body);tar.addfile(info,io.BytesIO(body))
        log('Package ready | Bytes: '+str(archive.stat().st_size))
        run('transfer game package',['scp','-F',str(helper.SSH_CONFIG),'-o','BatchMode=yes',str(archive),'homelab:'+release+'/bundle.tar.gz'],timeout=90)
        extract='import tarfile; from pathlib import Path; p=Path('+repr(release)+'); tarfile.open(p/"bundle.tar.gz").extractall(p,filter="data"); print("Game package extracted")'
        run('extract game package',ssh+['python3 -c '+shlex.quote(extract)])
        remote=r'''
from pathlib import Path
import subprocess,time,datetime,urllib.request,json,socket,os
base=Path(BASE);release=Path(RELEASE);logs=base/'deployment-logs';logs.mkdir(exist_ok=True)
logfile=logs/(VERSION+'.log');start=time.monotonic()
def log(s):
    with logfile.open('a') as f:f.write(datetime.datetime.now(datetime.timezone.utc).isoformat()+' | '+s+'\n')
    print(s,flush=True)
def command(args):
    r=subprocess.run(args,capture_output=True,text=True,timeout=300)
    log('Docker step exit code: '+str(r.returncode))
    if r.returncode:log((r.stderr or r.stdout)[-3000:]);raise RuntimeError('Docker operation failed')
    return r.stdout
log('START | Script: remote deployment Python | Purpose: build and start only warrior-kids container')
previous=None;changed=False
try:
    current=base/'current'
    if current.is_symlink():previous=current.resolve()
    existing=command(['docker','ps','-a','--filter','name=^/warrior-kids$','--format','{{.Names}}']).strip()
    if existing and not previous:raise RuntimeError('Unmanaged container with same name; refusing replacement')
    if not existing:
        s=socket.socket();s.bind(('192.168.0.27',8787));s.close()
    before=urllib.request.urlopen('http://127.0.0.1:8123',timeout=10).status
    if before!=200:raise RuntimeError('Home Assistant preflight did not pass')
    log('Home Assistant preflight HTTP 200; no HA configuration changes')
    os.chown(base/'logs',1000,1000)
    compose=['docker','compose','-p','warrior-kids','-f',str(release/'compose.yaml')]
    command(compose+['build']);log('Game image built')
    changed=True;command(compose+['up','-d','--no-build'])
    ready=False
    for attempt in range(30):
        try:
            data=json.load(urllib.request.urlopen('http://192.168.0.27:8787/health',timeout=2))
            if data.get('ok'):ready=True;break
        except Exception:time.sleep(1)
    if not ready:raise RuntimeError('Game health check failed')
    if urllib.request.urlopen('http://127.0.0.1:8123',timeout=10).status!=200:raise RuntimeError('Home Assistant postflight failed')
    if current.is_symlink():current.unlink()
    current.symlink_to(release,target_is_directory=True)
    log('Game health HTTP 200; Home Assistant HTTP 200; current release updated')
    log('END | Success | Exit code: 0 | Duration seconds: '+str(round(time.monotonic()-start,2)))
except Exception as e:
    log('Failure: '+type(e).__name__+': '+str(e))
    if changed:
        if previous:command(['docker','compose','-p','warrior-kids','-f',str(previous/'compose.yaml'),'up','-d','--no-build']);log('Previous game release restored')
        else:command(['docker','compose','-p','warrior-kids','-f',str(release/'compose.yaml'),'down']);log('Failed new game container stopped')
    log('END | Failure | Exit code: 1 | Duration seconds: '+str(round(time.monotonic()-start,2)))
    raise SystemExit(1)
'''
        remote=remote.replace('BASE',repr(base)).replace('RELEASE',repr(release)).replace('VERSION',repr(STAMP))
        run('build and start independent game container',ssh+["sudo -S -p '' python3 -c "+shlex.quote(remote)],SECRET+'\n',timeout=400)
        run('verify server game endpoint',ssh+["curl --fail --silent http://192.168.0.27:8787/health"])
        result={'url':'http://192.168.0.27:8787','release':release,'deployed_utc':STAMP,'log':str(LOG)}
        (ROOT/'work/deployment.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        log('DEPLOYED '+result['url']);exit_code=0
except Exception as e:
    log('FAIL | Step: '+STEP+' | '+type(e).__name__+' | '+str(e)[:500])
finally:
    log('END | '+('Success' if exit_code==0 else 'Failure')+' | Exit code: '+str(exit_code)+' | Duration seconds: '+str(round(time.monotonic()-START,2)))
    print('Run log: '+str(LOG),flush=True)
sys.exit(exit_code)
