#!/usr/bin/env python3
"""One selected classical PCFG tool over frozen sentences; no LLM client."""
import base64,hashlib,json,os,subprocess,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent.parent
CACHE=Path(os.environ.get('STANFORD_PCFG_CACHE','/tmp/stanford-pcfg-4.2.0'))
def digest(b):return hashlib.sha256(b).hexdigest()
def save(path,value):
 with path.open('xb') as f:f.write((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())
def main():
 for f in json.loads((ROOT/'rules-before-run.lock.json').read_bytes())['files']:assert digest((ROOT/f['path']).read_bytes())==f['sha256'],f['path']
 for f in json.loads((ROOT/'preservation.json').read_bytes())['files']:assert digest((REPO/f['path']).read_bytes())==f['sha256'],f['path']
 tool=json.loads((ROOT/'toolchain.json').read_bytes())
 for f in tool['files']:assert digest((CACHE/f['name']).read_bytes())==f['sha256'],f['name']
 out=ROOT/'results/parser';out.mkdir(parents=True,exist_ok=False)
 sentences=json.loads((ROOT/'inputs/sentences.json').read_bytes());expressions=json.loads((ROOT/'inputs/reader-expressions.json').read_bytes())
 lines=[]
 for kind,rows,textfield in [('S',sentences,'text'),('E',expressions,'raw_expression')]:
  for r in rows:lines.append(kind+'\t'+r['id']+'\t'+base64.b64encode(r[textfield].encode()).decode())
 (out/'input.tsv').write_text('\n'.join(lines)+'\n')
 common=['docker','run','--rm','--network','none','--cpus','2','--memory','4g','--user',str(os.getuid())+':'+str(os.getgid()),'--mount','type=bind,src='+str(ROOT)+',dst=/work','--mount','type=bind,src='+str(CACHE)+',dst=/tools,readonly','--workdir','/work',tool['java_image']]
 compile_command=common+['javac','-cp','/tools/stanford-parser.jar','-d','build','GrammarBridge.java']
 command=common+['java','-Xmx2g','-cp','/work/build:/tools/stanford-parser.jar','GrammarBridge','/tools/englishPCFG.ser.gz','/work/results/parser/input.tsv','/work/results/parser/raw.jsonl']
 meta=dict(toolchain=tool,compile_command=compile_command,command=command,source_sentences=len(sentences),tokenize_only_reader_lines=len(expressions),started_at=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),rules_lock_sha256=digest((ROOT/'rules-before-run.lock.json').read_bytes()),llm_calls=0)
 start=time.monotonic()
 try:
  compiled=subprocess.run(compile_command,capture_output=True,text=True,timeout=90);(out/'compile.stdout').write_text(compiled.stdout);(out/'compile.stderr').write_text(compiled.stderr);meta['compile_exit_code']=compiled.returncode
  if compiled.returncode:raise RuntimeError('Compilation failed')
  run=subprocess.run(command,capture_output=True,text=True,timeout=600);(out/'stdout.log').write_text(run.stdout);(out/'stderr.log').write_text(run.stderr);meta['exit_code']=run.returncode
  if run.returncode:raise RuntimeError('PCFG run failed')
 except Exception as e:meta['error']=repr(e);(out/'exception.txt').write_text(traceback.format_exc())
 meta['wall_seconds']=time.monotonic()-start;save(out/'metadata.json',meta);print(json.dumps({k:v for k,v in meta.items() if k not in ['toolchain','command','compile_command']},indent=2))
if __name__=='__main__':main()
