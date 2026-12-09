/** Clean staged build; publish exact inventoried files only after every check passes. */
import {build} from 'esbuild';
import {cpSync,mkdirSync,mkdtempSync,readdirSync,readFileSync,writeFileSync,existsSync,renameSync,rmSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const python=process.env.PYTHON??(existsSync('../.venv/bin/python')?'../.venv/bin/python':'python');
mkdirSync('.cache',{recursive:true});mkdirSync('.cache/build.lock');
const stage=mkdtempSync('.cache/static-');
const old=stage+'-previous';
try{
 const source={revision:execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim(),dirty:execFileSync('git',['status','--porcelain'],{encoding:'utf8'}).trim()!==''};
 const engine=execFileSync(python,['-c',"import tomllib;print(tomllib.load(open('../pyproject.toml','rb'))['project']['version'])"],{encoding:'utf8'}).trim();
 if(JSON.parse(readFileSync('node_modules/pyodide/package.json')).version!=='0.27.7')throw Error('Unexpected runtime version');
 const runtime=['pyodide.js','pyodide.asm.js','pyodide.asm.wasm','python_stdlib.zip','pyodide-lock.json'];
 mkdirSync(stage+'/runtime');
 for(const name of runtime)cpSync('node_modules/pyodide/'+name,stage+'/runtime/'+name);
 execFileSync(python,['prepare.py',stage],{stdio:'inherit'});
 await build({entryPoints:['src/main.ts','src/worker.ts'],bundle:true,outdir:stage,format:'iife',target:'es2022',sourcemap:false});
 cpSync('index.html',stage+'/index.html');cpSync('src/style.css',stage+'/style.css');
 cpSync('../tests/fixtures/full_hand_v1_checkdown.json',stage+'/checkdown.json');
 cpSync('../THIRD_PARTY_NOTICES.md',stage+'/ENGINE_NOTICES.txt');cpSync('NOTICES.md',stage+'/NOTICES.txt');
 const packages=JSON.parse(readFileSync('node_modules/pyodide/pyodide-lock.json')).packages;
 const expectedRuntime=[...runtime,packages.micropip.file_name,packages.packaging.file_name,'PYODIDE_LICENSE.txt','CPYTHON_LICENSE.txt','EMSCRIPTEN_LICENSE.txt'].sort();
 const wheel=`poker_pro_ai-${engine}-py3-none-any.whl`,pokerkit='pokerkit-0.7.8-py3-none-any.whl';
 const equal=(a,b)=>JSON.stringify(a.sort())===JSON.stringify(b.sort());
 if(!equal(readdirSync(stage+'/runtime'),expectedRuntime)||!equal(readdirSync(stage+'/wheels'),[wheel,pokerkit]))throw Error('Unexpected runtime/wheel inventory');
 const roots=['main.js','worker.js','index.html','style.css','checkdown.json','ENGINE_NOTICES.txt','NOTICES.txt'];
 if(!equal(readdirSync(stage),[...roots,'runtime','wheels']))throw Error('Unexpected static file inventory');
 const files=[...roots,...expectedRuntime.map(p=>'runtime/'+p),'wheels/'+wheel,'wheels/'+pokerkit].sort();
 const hashes={},inventory=[];
 for(const path of files){const data=readFileSync(stage+'/'+path);hashes[path]=createHash('sha256').update(data).digest('hex');inventory.push({path,bytes:data.length,sha256:hashes[path]});}
 writeFileSync(stage+'/manifest.json',JSON.stringify({v:1,source,pyodide:'0.27.7',engine,wheel:'wheels/'+wheel,pokerkit:'wheels/'+pokerkit,hashes,inventory},null,2)+'\n');
 if(existsSync('dist'))renameSync('dist',old);
 try{renameSync(stage,'dist');}catch(error){if(existsSync(old))renameSync(old,'dist');throw error;}
 rmSync(old,{recursive:true,force:true});
 console.log(`Clean static build ready: ${source.revision}, ${files.length} inventoried assets; no deployment performed`);
}finally{rmSync(stage,{recursive:true,force:true});rmSync('.cache/build.lock',{recursive:true,force:true});}
