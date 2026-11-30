"""Generate and validate the game's ElevenLabs music and additional sound effects.
Run with the existing ElevanLabs credential; raw sources and logs stay under work/.
Requires imageio-ffmpeg in work/tools (or an installed ffmpeg on PATH).
"""
from pathlib import Path
import sys,os,json,time,datetime,urllib.request,urllib.error,importlib.util,subprocess,shutil,array,wave,math
ROOT=Path(__file__).resolve().parents[2];START=time.monotonic();STAMP=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');LOGS=ROOT/'work/logs';LOGS.mkdir(parents=True,exist_ok=True);LOG=LOGS/('soundtrack-'+STAMP+'.log');STEP='initialize';code=1
OUT=ROOT/'public/audio';RAW=ROOT/'work/audio-sources';RAW.mkdir(parents=True,exist_ok=True)
def log(s):
 line=datetime.datetime.now(datetime.timezone.utc).isoformat()+' | '+s
 with LOG.open('a',encoding='utf-8') as f:f.write(line+'\n')
 print(line,flush=True)
def convert(args):
 result=subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-y']+args,capture_output=True,timeout=90)
 if result.returncode:raise RuntimeError('Audio conversion child exit '+str(result.returncode))
 return result.stdout
def request(endpoint,payload):
 req=urllib.request.Request('https://api.elevenlabs.io/v1/'+endpoint,data=json.dumps(payload).encode(),headers={'xi-api-key':key,'Content-Type':'application/json'},method='POST')
 with urllib.request.urlopen(req,timeout=240) as response:return response.read()
def save_credits():
 credits['music']=music_meta;credits['sounds']=sound_meta;credits['soundtrack_generation_date_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(OUT/'credits.json').write_text(json.dumps(credits,indent=2),encoding='utf-8')
log('START | Script: scripts/audio/generate-soundtrack.py | Purpose: generate, loop, normalize and validate children’s game audio | Retention: 90 days')
try:
 for p in LOGS.glob('soundtrack-*.log'):
  if time.time()-p.stat().st_mtime>90*86400:p.unlink()
 spec=importlib.util.spec_from_file_location('audio_access',Path(__file__).with_name('check-access.py'));access=importlib.util.module_from_spec(spec);spec.loader.exec_module(access);key=access.key_value()
 if not key:raise RuntimeError('ElevanLabs unavailable')
 ffmpeg=shutil.which('ffmpeg')
 if not ffmpeg:
  sys.path.insert(0,str(ROOT/'work/tools'));import imageio_ffmpeg;ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
 credits=json.loads((OUT/'credits.json').read_text());music_meta=credits.get('music',[]);sound_meta=credits['sounds']
 themes=[('race-theme','Starlight Speedway',2.0,'Original instrumental background music for a cheerful 3D spaceship racing game for six-year-old children. Bright playful space disco and melodic synth adventure, steady 120 BPM in D major, bouncy rounded synth bass, clean punchy but gentle drums, sparkling arpeggios, a catchy optimistic four-note lead motif and warm uplifting chords. Fun forward motion, little heroic flourishes, polished stereo mix. A continuous racing groove for looping: start immediately on the groove, maintain the same tempo and energy, end still in the groove without a final cadence, silence or fade. No vocals, speech, choir, scary drones, harsh distortion, explosive drops or loud stingers. Leave room for game sound effects.'),('adventure-theme','Little Star Explorers',2.4,'Original instrumental background music for a friendly children’s spaceship adventure among colourful planets. Warm magical space exploration, steady gentle 100 BPM in G major, twinkling celesta and soft marimba melody, rounded analogue synth bass, spacious shimmering pads, gentle brushed electronic percussion, a memorable hopeful four-note tune. Curious, brave, cosy and playful, polished soft stereo mix. Continuous background groove suitable for looping: start immediately with the groove and end still in the same groove without a final cadence, fade or silence. No vocals, speech, choir, harsh treble, scary atmosphere, heavy bass or dramatic loud changes. Leave room for game sound effects.')]
 for name,title,seam,prompt in themes:
  if any(m['file']==name+'.mp3' for m in music_meta) and (OUT/(name+'.mp3')).exists():log('SKIP existing validated '+name);continue
  STEP='generate '+name;log('STEP '+STEP+' | Requested duration: 60 seconds | Model: music_v2')
  source=RAW/(name+'.mp3')
  if not source.exists():source.write_bytes(request('music?output_format=mp3_48000_192',{'prompt':prompt,'music_length_ms':60000,'model_id':'music_v2','force_instrumental':True}))
  STEP='normalize and loop '+name
  pcm=convert(['-i',str(source),'-f','s16le','-ac','2','-ar','32000','pipe:1']);duration=len(pcm)/128000
  if duration<30:raise RuntimeError('Music response shorter than expected')
  end=duration-seam
  filt=f'[0:a]atrim=start={seam}:end={end},asetpts=PTS-STARTPTS[m];[0:a]atrim=start={end}:end={duration},asetpts=PTS-STARTPTS[t];[0:a]atrim=start=0:end={seam},asetpts=PTS-STARTPTS[h];[t][h]acrossfade=d={seam}:c1=tri:c2=tri[s];[m][s]concat=n=2:v=0:a=1,loudnorm=I=-22:TP=-8:LRA=7[out]'
  path=OUT/(name+'.mp3');convert(['-i',str(source),'-filter_complex',filt,'-map','[out]','-ar','32000','-ac','2','-codec:a','libmp3lame','-b:a','96k',str(path)])
  decoded=convert(['-i',str(path),'-f','s16le','-ac','2','-ar','32000','pipe:1']);samples=array.array('h',decoded)
  if sys.byteorder!='little':samples.byteswap()
  peak=max(abs(s) for s in samples)/32768
  if peak<.001 or peak>.6:raise RuntimeError('Music level validation failed')
  music_meta.append({'file':path.name,'title':title,'provider':'ElevenLabs','model':'music_v2','duration_seconds':round(len(decoded)/128000,3),'sample_rate':32000,'channels':2,'bitrate_kbps':96,'target_lufs':-22,'loop_crossfade_seconds':seam,'peak_dbfs':round(20*math.log10(peak),2)})
  save_credits();log('OK '+name+' | duration: '+str(round(len(decoded)/128000,2))+'s | bytes: '+str(path.stat().st_size)+' | peak dBFS: '+str(round(20*math.log10(peak),2)))
 sounds=[('boost-ready',1.2,'One distinctive spaceship full-charge ready chime: three clear ascending rounded crystal notes, then one warm satisfying bell with a shimmering star sparkle tail. Magical, happy, instantly recognizable energy refill notification. Gentle and clean, not an alarm.'),('warp',1.6,'One magical spaceship entering a wormhole: a deep warm rounded energy swell accelerating into a wide airy sci-fi whoosh with sparkling crystalline ripples and a smooth fading tail. Exciting playful hyperspace launch, powerful but gentle and not frightening.'),('boost',1.0,'One friendly spaceship turbo boost: a warm rounded electronic whoosh rising smoothly into a sparkly short tail. Clear forward acceleration, playful soft arcade sound, no aggressive roar.'),('drift',.7,'One clear short drift-ready signal: a playful rising three-note electric sparkle that says the turbo is charged. Soft rounded notes, clean attack and decay, cheerful arcade spaceship game.'),('power',.9,'One magical sci-fi power activation: a soft luminous shimmer blooming into a rounded resonant ping with a tiny sparkling tail. Upbeat and clearly different from a laser.'),('shield',.9,'One protective energy bubble appearing around a spaceship: soft bouncy glassy bloop swelling into a smooth warm shimmering ring, gentle playful cartoon effect.'),('hit',.5,'One gentle cartoon spaceship bump: a soft low rubbery bonk and tiny wobble. Mild and friendly, never frightening, no explosion or harsh crash.'),('lap',1.2,'One short cheerful lap-complete fanfare: four bright rounded bell-like synth notes stepping upward with a clean little sparkling flourish. Positive, energetic and gentle.'),('finish',2.3,'One cheerful race finish victory fanfare for children: a bright triumphant rising melody in warm synth brass and sparkling bells, four or five notes with a satisfying happy ending. Short, gentle, celebratory.'),('countdown',.5,'One clean rounded electronic countdown beep, medium pitch, very short onset and smooth short decay. Friendly clear arcade racing countdown tick.'),('launch',.8,'One joyful race GO signal: a bright higher-pitched rounded electronic ping followed by a tiny airy launch whoosh. Energetic but gentle, clearly a start cue.')]
 for name,duration,prompt in sounds:
  if any(s['file']==name+'.wav' for s in sound_meta) and (OUT/(name+'.wav')).exists():log('SKIP existing validated '+name);continue
  STEP='generate '+name;log('STEP '+STEP+' | Model: eleven_text_to_sound_v2')
  raw=request('sound-generation?output_format=pcm_44100',{'text':prompt+' Isolated sound for a six-year-old child. No voices, background music or harsh high frequencies.','duration_seconds':duration,'prompt_influence':.75,'model_id':'eleven_text_to_sound_v2','loop':False})
  samples=array.array('h',raw[:len(raw)//2*2])
  if sys.byteorder!='little':samples.byteswap()
  samples=samples[:int(44100*duration)];peak=max(abs(s) for s in samples)
  if peak<20:raise RuntimeError('Silent sound response')
  gain=min(1,32767*10**(-13/20)/peak)
  for i,s in enumerate(samples):samples[i]=int(s*gain*max(0,min(1,i/220,(len(samples)-1-i)/2205)))
  if sys.byteorder!='little':samples.byteswap()
  path=OUT/(name+'.wav')
  with wave.open(str(path),'wb') as wav:wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(44100);wav.writeframes(samples.tobytes())
  sound_meta.append({'file':path.name,'duration_seconds':round(len(samples)/44100,3),'sample_rate':44100,'channels':1,'peak_ceiling_dbfs':-13,'provider':'ElevenLabs','model':'eleven_text_to_sound_v2'});save_credits();log('OK '+name+' | frames: '+str(len(samples))+' | bytes: '+str(path.stat().st_size))
 code=0
except urllib.error.HTTPError as e:
 try:detail=json.loads(e.read()).get('detail',{});status=detail.get('status','unknown') if isinstance(detail,dict) else 'request rejected'
 except Exception:status='unknown'
 log('FAIL | Step: '+STEP+' | HTTP '+str(e.code)+' | Provider status: '+str(status))
except Exception as e:log('FAIL | Step: '+STEP+' | '+type(e).__name__+' | '+(str(e)[:160] if isinstance(e,RuntimeError) else 'See failed step'))
finally:log('END | '+('Success' if code==0 else 'Failure')+' | Exit code: '+str(code)+' | Duration seconds: '+str(round(time.monotonic()-START,2)))
print('Run log: '+str(LOG));raise SystemExit(code)
