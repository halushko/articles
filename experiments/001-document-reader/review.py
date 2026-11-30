"""Self-contained manual inspection. Rendering never changes model outputs."""
import json

TEMPLATE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Qwen document reading · Manual review</title>
<style>
:root{font:15px/1.5 system-ui,sans-serif;color:#1d304d;background:#f2f5f9}*{box-sizing:border-box}
body{margin:0}header{padding:20px 28px;background:#fff;border-bottom:1px solid #dce3ef}
h1{font-size:24px;margin:0 0 8px}h2{font-size:19px}p{margin:6px 0}
nav{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}button,select,textarea{font:inherit;border-radius:7px;padding:8px;border:1px solid #bbc9df;background:white;color:inherit}
button{cursor:pointer}button.active{background:#3157e5;color:white;border-color:#3157e5}
main{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px;padding:20px}
section{min-width:0}article{background:white;padding:16px;border:1px solid #dce3ef;border-radius:10px;margin-bottom:12px}
article.selected{border:2px solid #3157e5;padding:15px}.tag{font-size:12px;color:#326c52}.bad{color:#af3636}
pre{white-space:pre-wrap;overflow-wrap:anywhere;margin:0;font:13px/1.65 ui-monospace,monospace}
.source{background:white;border:1px solid #dce3ef;border-radius:10px;padding:20px;max-height:78vh;overflow:auto;position:sticky;top:16px}
mark{background:#fff0a8}dl{display:grid;grid-template-columns:110px 1fr;gap:6px;margin:12px 0;font-size:13px}
dt{color:#77849b}dd{margin:0;overflow-wrap:anywhere}.quote{border-left:3px solid #bbc9df;padding-left:12px;color:#425877;margin:12px 0;white-space:pre-wrap}
textarea{width:100%;min-height:58px;margin-top:8px}.warning{color:#8b6224}#errors{padding:12px 28px;color:#af3636}
@media(max-width:800px){main{grid-template-columns:1fr}.source{position:static;max-height:55vh}main>section:first-child{order:2}}
</style>
<header><h1>Document reading · Qwen</h1>
<p id="run"></p><p class="warning">Quote matching checks provenance. Meaning and completeness require human review.</p>
<nav id="documents"></nav><button id="export">Export review notes</button></header>
<div id="errors"></div><main><section id="claims"></section><section><h2 id="source-title">Source</h2><pre class="source" id="source"></pre></section></main>
<script type="application/json" id="dataset">__DATA__</script>
<script>
const data=JSON.parse(document.querySelector('#dataset').textContent);
let selectedDocument=0;
let selectedClaim=null;
const key='qwen-review-'+data.summary.run_id;
let annotations={};
try{annotations=JSON.parse(localStorage.getItem(key)||'{}')}catch{}
const make=(tag,text,cls)=>{const e=document.createElement(tag);e.textContent=text??'';if(cls)e.className=cls;return e};
function sourceView(sourceDocument,link){
 const target=document.querySelector('#source');
 target.replaceChildren();
 if(!sourceDocument)return;
 const chars=Array.from(sourceDocument.source);
 const ranges=(link?.matches||[]).map(match=>[match.start_char,match.end_char]).sort((a,b)=>a[0]-b[0]);
 let cursor=0;
 for(const [start,end] of ranges){
  if(start<cursor)continue;
  target.append(document.createTextNode(chars.slice(cursor,start).join('')));
  target.append(make('mark',chars.slice(start,end).join('')));
  cursor=end;
 }
 target.append(document.createTextNode(chars.slice(cursor).join('')));
 target.querySelector('mark')?.scrollIntoView({block:'nearest'});
}
function render(){
 const documentData=data.documents[selectedDocument];
 document.querySelector('#run').textContent=data.summary.run_id;
 const nav=document.querySelector('#documents');nav.replaceChildren();
 data.documents.forEach((source,index)=>{
  const button=make('button',source.path,index===selectedDocument?'active':'');
  button.onclick=()=>{selectedDocument=index;selectedClaim=null;render()};
  nav.append(button);
 });
 const list=document.querySelector('#claims');list.replaceChildren();
 const errors=document.querySelector('#errors');
 errors.textContent=(data.summary.preflight_errors||[]).join(' · ');
 if(!documentData){sourceView(undefined);return}
 document.querySelector('#source-title').textContent=documentData.path;
 sourceView(documentData,documentData.validation.links[selectedClaim]);
 const results=documentData.claims?.claims;
 const claims=Array.isArray(results)?results:[];
 const diagnostics=make('article');
 diagnostics.append(make('strong',claims.length+' claims · '+documentData.validation.quote_supported_count+' exact quote links · '+documentData.validation.errors.length+' validation errors'));
 if(documentData.validation.errors.length)diagnostics.append(make('pre',JSON.stringify(documentData.validation.errors,null,2),'bad'));
 list.append(diagnostics);
 claims.forEach((value,index)=>{
  const claim=value&&typeof value==='object'?value:{};
  const link=documentData.validation.links[index];
  const id=link?.claim_id||documentData.path+'-'+index;
  const article=make('article','',selectedClaim===index?'selected':'');
  const select=make('button',id+' · Show quote');select.onclick=()=>{selectedClaim=index;render()};
  article.append(select,make('p','Quote provenance: '+(link?.match_status||'invalid'),link?.matches.length?'tag':'bad'));
  const values=make('dl');
  for(const field of ['participant','speaker','action','object','condition','result','negation','modality','statement_type','decision_status','temporal_scope','scope']){
   values.append(make('dt',field),make('dd',claim[field]===null?'UNKNOWN':String(claim[field])));
  }
  article.append(values,make('div',claim.quote,'quote'));
  article.append(make('p','Unknowns: '+JSON.stringify(claim.unknowns)),make('p','Ambiguities: '+JSON.stringify(claim.ambiguities)));
  const review=make('select');
  review.setAttribute('aria-label','Manual judgement '+id);
  for(const value of ['unreviewed','accept','revise','reject']){
   const option=make('option',value);option.value=value;review.append(option);
  }
  const note=make('textarea');note.placeholder='Manual review note';note.setAttribute('aria-label','Review note '+id);
  review.value=annotations[id]?.judgement||'unreviewed';note.value=annotations[id]?.note||'';
  const save=()=>{annotations[id]={judgement:review.value,note:note.value};localStorage.setItem(key,JSON.stringify(annotations))};
  review.onchange=save;note.oninput=save;article.append(review,note);list.append(article);
 });
 const raw=make('details');raw.append(make('summary','Full model answer and reasoning'),make('pre',documentData.raw));list.append(raw);
}
document.querySelector('#export').onclick=()=>{
 const artifact={run_id:data.summary.run_id,exported_at:new Date().toISOString(),annotations};
 const url=URL.createObjectURL(new Blob([JSON.stringify(artifact,null,2)],{type:'application/json'}));
 const anchor=document.createElement('a');anchor.href=url;anchor.download=data.summary.run_id+'-manual-review.json';anchor.click();
 setTimeout(()=>URL.revokeObjectURL(url),1000);
};
render();
</script></html>"""


def render_review(run):
    summary = json.loads((run / "summary.json").read_bytes())
    documents = []
    for result in summary["results"]:
        directory = run / result["directory"]
        documents.append({
            "path":result["document"],
            "source":(directory / "source.md").read_bytes().decode("utf-8"),
            "validation":json.loads((directory / "validation.json").read_bytes()),
            "claims":json.loads((directory / "claims.json").read_bytes()) if (directory / "claims.json").exists() else None,
            "raw":(directory / "response.body").read_bytes().decode("utf-8", errors="replace"),
        })
    encoded = json.dumps({"summary":summary,"documents":documents},ensure_ascii=False).replace("<",chr(92)+"u003c")
    (run / "review.html").write_text(TEMPLATE.replace("__DATA__",encoded),encoding="utf-8")

    lines = ["# Document reading run " + run.name, "",
             "Machine quote provenance is checked. Semantic review is pending.", ""]
    for document in documents:
        lines += ["## " + document["path"], "",
                  "Validation errors: " + str(len(document["validation"]["errors"])), ""]
        claims = document["claims"].get("claims",[]) if isinstance(document["claims"],dict) else []
        for index, value in enumerate(claims):
            claim = value if isinstance(value, dict) else {}
            link = document["validation"]["links"][index]
            lines += ["### " + link["claim_id"], "",
                      "**Quote provenance** " + link["match_status"], "",
                      "~~~text", str(claim.get("quote","")), "~~~", "",
                      "~~~json",json.dumps(claim,ensure_ascii=False,indent=2),"~~~",""]
    (run / "review.md").write_text("\n".join(lines),encoding="utf-8")
