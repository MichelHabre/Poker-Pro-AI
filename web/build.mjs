import { build } from 'esbuild';
import {cpSync,mkdirSync,readdirSync,readFileSync,writeFileSync,existsSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
mkdirSync('dist/runtime',{recursive:true});
for(const name of ['pyodide.js','pyodide.asm.js','pyodide.asm.wasm','python_stdlib.zip','pyodide-lock.json'])cpSync('node_modules/pyodide/'+name,'dist/runtime/'+name);
execFileSync(process.env.PYTHON??(existsSync('../.venv/bin/python')?'../.venv/bin/python':'python'),['prepare.py'],{stdio:'inherit'});
await build({entryPoints:['src/main.ts','src/worker.ts'],bundle:true,outdir:'dist',format:'iife',target:'es2022',sourcemap:false});
cpSync('index.html','dist/index.html');cpSync('src/style.css','dist/style.css');
cpSync('../tests/fixtures/full_hand_v1_checkdown.json','dist/checkdown.json');
cpSync('../THIRD_PARTY_NOTICES.md','dist/ENGINE_NOTICES.txt');cpSync('NOTICES.md','dist/NOTICES.txt');
const hashes={};
for(const directory of ['runtime','wheels'])for(const f of readdirSync('dist/'+directory)){const p=directory+'/'+f;hashes[p]=createHash('sha256').update(readFileSync('dist/'+p)).digest('hex');}
const wheel=readdirSync('dist/wheels').find(f=>f.startsWith('poker_pro_ai-0.3.0-'));
if(!wheel)throw new Error('Expected engine version0.3.0');
writeFileSync('dist/manifest.json',JSON.stringify({v:1,pyodide:'0.27.7',engine:'0.3.0',wheel:'wheels/'+wheel,pokerkit:'wheels/pokerkit-0.7.8-py3-none-any.whl',hashes},null,2));
console.log('Static local build ready; no deployment performed');
