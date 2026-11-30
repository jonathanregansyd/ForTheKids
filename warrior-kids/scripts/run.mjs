import {spawn} from 'node:child_process';
import {mkdirSync,appendFileSync,readdirSync,statSync,unlinkSync} from 'node:fs';
import {resolve} from 'node:path';
const task=process.argv[2]||'test', root=resolve(import.meta.dirname,'..'), dir=resolve(root,'work/logs');
mkdirSync(dir,{recursive:true});
for(const f of readdirSync(dir)){if(f.endsWith('.log')&&Date.now()-statSync(resolve(dir,f)).mtimeMs>90*86400000)unlinkSync(resolve(dir,f));}
const start=Date.now(), path=resolve(dir,task+'-'+new Date().toISOString().replace(/[:.]/g,'-')+'.log');
const log=s=>{appendFileSync(path,s+'\n');console.log(s);};
log('START '+new Date().toISOString()+' | Script: scripts/run.mjs '+task+' | Purpose: '+({install:'install pinned game dependencies',dev:'serve local game preview',build:'build production game',test:'verify game simulation and multiplayer'}[task]||task));
const commands={install:[process.platform==='win32'?'npm.cmd':'npm',['install','--no-audit','--no-fund']],dev:[process.execPath,['node_modules/vite/bin/vite.js','--host','127.0.0.1']],build:[process.execPath,['node_modules/vite/bin/vite.js','build']],test:[process.execPath,['--test','tests/simulation.test.mjs','tests/server.test.mjs','tests/viewport.test.mjs','tests/audio.test.mjs']]};
if(!commands[task]){log('END '+new Date().toISOString()+' | Failure: unknown task | Exit code: 1 | Duration ms: '+(Date.now()-start));process.exit(1);}
const [bin,args]=commands[task];
const child=spawn(bin,args,{cwd:root,windowsHide:true,shell:task==='install'&&process.platform==='win32',env:process.env});
for(const stream of [child.stdout,child.stderr])stream.on('data',b=>{process.stdout.write(b);appendFileSync(path,b);});
let ended=false;function finish(code,signal){if(ended)return;ended=true;log('END '+new Date().toISOString()+' | '+(code===0?'Success':'Failure/interrupted')+' | Exit code: '+code+' | Signal: '+(signal||'none')+' | Duration ms: '+(Date.now()-start));process.exitCode=code||0;}
child.on('error',e=>{log('Failed step: launch child | '+e.code);finish(1);});child.on('exit',finish);
for(const sig of ['SIGINT','SIGTERM'])process.on(sig,()=>child.kill(sig));
console.log('Run log: '+path);
