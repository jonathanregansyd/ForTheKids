"""Read only: inspect iPad management capabilities already present in HomeLab."""
from pathlib import Path
import importlib.util,datetime,time,subprocess,shlex,json
ROOT=Path(__file__).resolve().parents[1];HOME=Path('C:/Users/User/Documents/Codex/HomeLab');start=time.monotonic();stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');LOG=ROOT/'work/logs'/('ipad-inspection-'+stamp+'.log');secret=None;step='initialization';code=1

def log(s):
    if secret:s=s.replace(secret,'[REDACTED]')
    line=datetime.datetime.now(datetime.timezone.utc).isoformat()+' | '+s
    with LOG.open('a',encoding='utf-8') as f:f.write(line+'\n')
    print(line,flush=True)
log('START | Script: scripts/inspect-ipads.py and remote Python read-only query | Purpose: inspect existing iPad registration and management services | Retention: 90 days')
try:
    spec=importlib.util.spec_from_file_location('homelab',HOME/'tools/homelab.py');helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    secret,_=helper.read_secret('HLLogon')
    if not secret:raise RuntimeError('Existing sudo credential unavailable')
    remote=r'''
import json,pathlib,subprocess,urllib.request
base=pathlib.Path('/opt/homeassistant/config/.storage')
entries=json.loads((base/'core.config_entries').read_text())['data']['entries']
domains={e['entry_id']:e['domain'] for e in entries}
result={'mobile_app_devices':[],'ipad_registry':[]}
for entry in entries:
    if entry['domain']=='mobile_app':
        data=entry.get('data',{})
        result['mobile_app_devices'].append({k:data.get(k) for k in ['device_name','manufacturer','model','os_name','os_version']})
for device in json.loads((base/'core.device_registry').read_text())['data']['devices']:
    if 'ipad' in str(device.get('name','')).lower() or 'ipad' in str(device.get('model','')).lower():
        result['ipad_registry'].append({'name':device.get('name'),'model':device.get('model'),'manufacturer':device.get('manufacturer'),'connections':[domains.get(i,'unknown') for i in device.get('config_entries',[])]})
result['containers']=subprocess.check_output(['docker','ps','--format','{{.Names}} | {{.Image}}'],text=True).splitlines()
result['game_health']=json.load(urllib.request.urlopen('http://192.168.0.27:8787/health',timeout=5))
print(json.dumps(result))
'''
    step='SSH read-only registration query';result=subprocess.run(helper.ssh_args()+["sudo -S -p '' python3 -c "+shlex.quote(remote)],input=secret+'\n',capture_output=True,text=True,timeout=35)
    if result.returncode:log('Child exit code: '+str(result.returncode)+' | '+result.stderr[:500]);raise RuntimeError('Remote inspection failed')
    safe=json.loads(result.stdout);log(json.dumps(safe,indent=2));code=0
except Exception as e:log('FAIL | Step: '+step+' | '+type(e).__name__+' | '+str(e)[:300])
finally:log('END | '+('Success' if code==0 else 'Failure')+' | Exit code: '+str(code)+' | Duration seconds: '+str(round(time.monotonic()-start,2)))
print('Run log: '+str(LOG));raise SystemExit(code)
