import os,sys,json,time,datetime,pathlib,urllib.request,urllib.error,wave,array,math,importlib.util
ROOT=pathlib.Path(__file__).resolve().parents[2]
LOGDIR=ROOT/'work'/'logs'; LOGDIR.mkdir(parents=True,exist_ok=True)
START=time.monotonic(); LOG=LOGDIR/('audio-generation-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.log')
def log(s):
    with LOG.open('a',encoding='utf-8') as f:f.write(s+'\n')
log('START '+datetime.datetime.now(datetime.timezone.utc).isoformat()+' | Script: scripts/audio/generate-sounds.py | Purpose: generate three child-friendly game sound effects with ElevenLabs | Retention: timestamped history, review after 90 days')
code=1; step='read existing credential'
try:
    spec=importlib.util.spec_from_file_location('audio_access',pathlib.Path(__file__).with_name('check-access.py')); module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    key=module.key_value()
    if not key:raise RuntimeError('ElevanLabs unavailable')
    out=ROOT/'public'/'audio'; out.mkdir(parents=True,exist_ok=True)
    sounds=[
      ('laser',0.5,0.35,'One very short gentle rounded sci-fi laser pew for a cheerful spaceship game for six-year-old children. A clean soft rising and falling electronic blip, immediate onset, brief decay. No harsh buzz, no impact, no voice, no music, no background noise.'),
      ('asteroid',0.6,0.6,'One soft playful asteroid breaking into sparkles, a short rounded plop with a tiny sandy crumble and a delicate sparkling tail. Friendly cartoon space game for young children. No loud boom, no harsh crack, no voice, no music, no background ambience.'),
      ('checkpoint',0.7,0.65,'One tiny cheerful rising two-note checkpoint chime for a colourful spaceship racing game for young children, soft clear bell-like electronic tones with a short sparkling tail. Pleasant and gentle, no harsh high frequencies, no voice, no background music.')]
    meta=[]
    for name,duration,trim,prompt in sounds:
        step='generate '+name
        payload={'text':prompt,'duration_seconds':duration,'prompt_influence':0.75,'model_id':'eleven_text_to_sound_v2','loop':False}
        request=urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=pcm_44100',data=json.dumps(payload).encode(),headers={'xi-api-key':key,'Content-Type':'application/json'},method='POST')
        with urllib.request.urlopen(request,timeout=120) as response:raw=response.read()
        if len(raw)<1000:raise RuntimeError('Audio response unexpectedly short')
        samples=array.array('h');samples.frombytes(raw[:len(raw)//2*2])
        if sys.byteorder!='little':samples.byteswap()
        samples=samples[:int(44100*trim)]
        peak=max(abs(s) for s in samples)
        if peak<1:raise RuntimeError('Silent audio response')
        gain=min(1.0,(32767*10**(-13/20))/peak)
        attack=220;release=2205
        for i,s in enumerate(samples):
            fade=min(1.0,i/attack,(len(samples)-1-i)/release)
            samples[i]=int(s*gain*max(0,fade))
        if sys.byteorder!='little':samples.byteswap()
        path=out/(name+'.wav')
        with wave.open(str(path),'wb') as wav:
            wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(44100);wav.writeframes(samples.tobytes())
        info={'file':name+'.wav','duration_seconds':round(len(samples)/44100,3),'sample_rate':44100,'channels':1,'peak_ceiling_dbfs':-13,'provider':'ElevenLabs','model':'eleven_text_to_sound_v2'}
        meta.append(info)
        log('OK | '+name+' | WAV validated | frames: '+str(len(samples))+' | bytes: '+str(path.stat().st_size))
        print(name+'.wav created')
    (out/'credits.json').write_text(json.dumps({'sounds':meta,'generation_date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2),encoding='utf-8')
    code=0
except urllib.error.HTTPError as e:
    log('FAIL | Step: '+step+' | HTTP status: '+str(e.code));print('Generation failed at '+step+': HTTP '+str(e.code))
except Exception as e:
    log('FAIL | Step: '+step+' | Error type: '+type(e).__name__);print('Generation failed at '+step+': '+type(e).__name__)
finally:
    log('END '+datetime.datetime.now(datetime.timezone.utc).isoformat()+' | Status: '+('success' if code==0 else 'failure')+' | Duration seconds: '+str(round(time.monotonic()-START,3))+' | Exit code: '+str(code))
    print('Run log: '+str(LOG))
sys.exit(code)
