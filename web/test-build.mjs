/** Isolated clean-build regression; never edits the checkout's reviewed locks. */
import assert from 'node:assert/strict';
import {cpSync,mkdirSync,mkdtempSync,readFileSync,writeFileSync,readdirSync,symlinkSync,rmSync,existsSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const web=fileURLToPath(new URL('.',import.meta.url)),repo=path.dirname(web.slice(0,-1));
const root=mkdtempSync(path.join(web,'.cache/build-check-')),target=path.join(root,'web');mkdirSync(target);
const candidate=process.env.PYTHON??(existsSync(path.join(repo,'.venv/bin/python'))?path.join(repo,'.venv/bin/python'):'python');
const interpreter=spawnSync(candidate,['-c','import sys;print(sys.executable)'],{encoding:'utf8'});
assert.equal(interpreter.status,0,'Python interpreter must be available');
const python=interpreter.stdout.trim();
const projectBytes=readFileSync(path.join(repo,'pyproject.toml'),'utf8');
const baseline=JSON.parse(spawnSync(python,['-c',"import tomllib,json,sys; print(json.dumps(tomllib.load(open(sys.argv[1],'rb'))['project']['version']))",path.join(repo,'pyproject.toml')],{encoding:'utf8'}).stdout);
// PEP 440 stable and alpha baselines: alpha1 -> alpha2; stable -> next patch.
const parts=baseline.match(/^(\d+)\.(\d+)\.(\d+)(?:a(\d+))?$/);
assert(parts,'release baseline must be a stable or alpha package version');
const [,major,minor,patch,alpha]=parts;
const future=alpha===undefined?`${major}.${minor}.${Number(patch)+1}`:`${major}.${minor}.${patch}a${Number(alpha)+1}`;
assert.notEqual(future,baseline);
const run=()=>spawnSync(process.execPath,['build.mjs'],{cwd:target,env:{...process.env,PYTHON:python},encoding:'utf8',timeout:120000});
let checks=0;
try{
 for(const name of ['pyproject.toml','README.md','src'])cpSync(path.join(repo,name),path.join(root,name),{recursive:true});
 for(const name of ['build.mjs','prepare.py','index.html','NOTICES.md','vendor-lock.json','src'])cpSync(path.join(web,name),path.join(target,name),{recursive:true});
 cpSync(path.join(repo,'THIRD_PARTY_NOTICES.md'),path.join(root,'THIRD_PARTY_NOTICES.md'));
 mkdirSync(path.join(root,'tests/fixtures'),{recursive:true});cpSync(path.join(repo,'tests/fixtures/full_hand_v1_checkdown.json'),path.join(root,'tests/fixtures/full_hand_v1_checkdown.json'));
 symlinkSync(path.join(web,'node_modules'),path.join(target,'node_modules'),'dir');mkdirSync(path.join(target,'.cache'));
 for(const name of readdirSync(path.join(web,'.cache'))){if(name.endsWith('.txt')||name.endsWith('.whl'))cpSync(path.join(web,'.cache',name),path.join(target,'.cache',name));}
 const lockpath=path.join(target,'vendor-lock.json'),original=readFileSync(lockpath),lock=JSON.parse(original);
 let result=run();assert.equal(result.status,0,result.stderr);const first=readFileSync(path.join(target,'dist/manifest.json'));checks++;
 for(const name of ['unreviewed.txt','wheels/poker_pro_ai-0.2.0-py3-none-any.whl','runtime/obsolete.wasm'])writeFileSync(path.join(target,'dist',name),'stale');
 result=run();assert.equal(result.status,0,result.stderr);const second=readFileSync(path.join(target,'dist/manifest.json'));assert.deepEqual(first,second);checks++;
 const manifest=JSON.parse(second);assert.equal(manifest.inventory.length,19);assert.equal(manifest.source.revision.length,40);
 assert.deepEqual(readdirSync(path.join(target,'dist/wheels')).sort(),[`poker_pro_ai-${baseline}-py3-none-any.whl`,'pokerkit-0.7.8-py3-none-any.whl']);
 assert(!readdirSync(path.join(target,'dist')).includes('unreviewed.txt'));assert(!readdirSync(path.join(target,'dist/runtime')).includes('obsolete.wasm'));assert.deepEqual(readFileSync(lockpath),original);checks++;
 for(const key of Object.keys(lock)){
  const missing={...lock};delete missing[key];writeFileSync(lockpath,JSON.stringify(missing));result=run();assert.notEqual(result.status,0,'missing lock '+key);assert.deepEqual(readFileSync(path.join(target,'dist/manifest.json')),second);checks++;
 }
 writeFileSync(lockpath,original);
 for(const key of ['pokerkit','pyodide.js','pyodide.asm.js','pyodide.asm.wasm','python_stdlib.zip','pyodide-lock.json']){const bad={...lock,[key]:'0'.repeat(64)};writeFileSync(lockpath,JSON.stringify(bad));assert.notEqual(run().status,0);checks++;}
 writeFileSync(lockpath,original);
 for(const name of ['PYODIDE_LICENSE.txt','CPYTHON_LICENSE.txt','EMSCRIPTEN_LICENSE.txt','pokerkit-0.7.8-py3-none-any.whl','packaging-24.2-py3-none-any.whl','micropip-0.9.0-py3-none-any.whl']){
  const file=path.join(target,'.cache',name),data=readFileSync(file);writeFileSync(file,'corrupt');assert.notEqual(run().status,0,'corrupt '+name);writeFileSync(file,data);checks++;
 }
 assert.deepEqual(readFileSync(lockpath),original);assert.deepEqual(readFileSync(path.join(target,'dist/manifest.json')),second);checks++;
 const project=path.join(root,'pyproject.toml');
 writeFileSync(project,projectBytes.replace(`version = "${baseline}"`,`version = "${future}"`));
 result=run();assert.equal(result.status,0,result.stderr);assert.equal(JSON.parse(readFileSync(path.join(target,'dist/manifest.json'))).engine,future);
 assert.deepEqual(readdirSync(path.join(target,'dist/wheels')).sort(),[`poker_pro_ai-${future}-py3-none-any.whl`,'pokerkit-0.7.8-py3-none-any.whl']);checks++;
 writeFileSync(project,projectBytes);result=run();assert.equal(result.status,0,result.stderr);assert.deepEqual(readFileSync(path.join(target,'dist/manifest.json')),second);checks++;
 console.log(JSON.stringify({checks,inventory_assets:19,byte_identical_repeated_build:true,locks_unchanged:true,failed_build_preserves_previous_output:true}));
}finally{rmSync(root,{recursive:true,force:true});}
