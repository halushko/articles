"""Side-by-side records for manual semantic assessment."""
import html
import json

STYLE = """body{font:15px/1.5 system-ui;color:#24324c;background:#f4f6fa;margin:24px}
h1{font-size:25px}main{display:grid;grid-template-columns:1fr 1fr;gap:20px}
section{min-width:0}article,.group{background:white;border:1px solid #dce2ec;border-radius:10px;padding:16px;margin:12px 0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.5 ui-monospace,monospace}
.quote{border-left:3px solid #8ba2db;padding-left:12px;white-space:pre-wrap}.bad{color:#ac3434}.muted{color:#6f7c91}
table{border-collapse:collapse;background:white;width:100%;font-size:13px}td,th{padding:8px;border:1px solid #e1e6ef;text-align:left}
@media(max-width:800px){main{grid-template-columns:1fr}}"""


def escape(value):
    return html.escape(str(value))


def render(run):
    summary = json.loads((run/"summary.json").read_bytes())
    rows = summary["results"]
    comparison = []
    fragments = ["<!doctype html><html lang=en><meta charset=utf-8>",
                 "<meta name=viewport content='width=device-width,initial-scale=1'>",
                 "<title>Experiment 002 technical pilot</title><style>"+STYLE+"</style>",
                 "<h1>Experiment 002 · technical comparison</h1>",
                 "<p>All semantic judgements remain unreviewed. Exact citations are mechanical checks.</p>",
                 "<p>"+escape(run.name)+"</p>",
                 "<table><tr><th>Request</th><th>Seconds</th><th>Input</th><th>Output</th><th>JSON / schema</th><th>Target quotes</th></tr>"]
    markdown = ["# Experiment 002 technical pilot","",
                "Semantic assessment is pending. Counts are raw returned records, without semantic deduplication.","",
                "| Request | Seconds | Input tokens | Output tokens | JSON/schema | Target quotes/claims |",
                "| --- | --- | --- | --- | --- | --- |"]
    for row in rows:
        cells = [row["request_id"],str(round(row["wall_seconds"],3)),row["input_tokens"],row["output_tokens"],
                 str(row["json_valid"])+"/"+str(row["schema_valid"]),str(row["exact_target_count"])+"/"+str(row["claim_count"])]
        fragments.append("<tr>"+"".join("<td>"+escape(cell)+"</td>" for cell in cells)+"</tr>")
        markdown.append("| "+" | ".join(str(cell) for cell in cells)+" |")
    fragments.append("</table><h2>Group totals</h2><pre>"+escape(json.dumps(summary["groups"],indent=2))+"</pre><main>")
    for mode in ("paragraph","sentence"):
        fragments.append("<section><h2>"+escape(mode)+"</h2>")
        markdown += ["","## "+mode,""]
        for row in [r for r in rows if r["mode"]==mode]:
            directory = run/row["directory"]
            validation = json.loads((directory/"validation.json").read_bytes())
            payload = json.loads((directory/"claims.json").read_bytes()) if (directory/"claims.json").exists() else None
            claims = payload.get("claims",[]) if isinstance(payload,dict) else []
            if not isinstance(claims,list):
                claims = []
            fragments.append("<div class=group><h3>"+escape(row["request_id"])+"</h3><details><summary>Exact target / context</summary><pre>"+escape((directory/"target.txt").read_bytes().decode())+"</pre>")
            if (directory/"context.txt").exists():
                fragments.append("<pre>"+escape((directory/"context.txt").read_bytes().decode())+"</pre>")
            fragments.append("</details>")
            if validation["errors"]:
                fragments.append("<details><summary class=bad>Validation diagnostics</summary><pre>"+escape(json.dumps(validation["errors"],ensure_ascii=False,indent=2))+"</pre></details>")
            markdown += ["### "+row["request_id"],""]
            for index, claim in enumerate(claims):
                link = validation["links"][index]
                record = {"request_id":row["request_id"],"claim_id":link["claim_id"],"mode":mode,
                          "semantic_judgement":None,"claim":claim,"evidence":link}
                comparison.append(record)
                state = "exact target quote" if link["target_matches"] else "quote failed target check"
                fragments.append("<article><strong>"+escape(link["claim_id"])+"</strong><p class=muted>Semantic review: unreviewed · "+escape(state)+"</p><pre>"+escape(json.dumps(claim,ensure_ascii=False,indent=2))+"</pre><details><summary>Exact source positions</summary><pre>"+escape(json.dumps(link,indent=2))+"</pre></details></article>")
                markdown += ["#### "+link["claim_id"],"","Semantic judgement: unreviewed; "+state+".","",
                             "~~~json",json.dumps(claim,ensure_ascii=False,indent=2),"~~~",""]
            fragments.append("</div>")
        fragments.append("</section>")
    fragments.append("</main></html>")
    (run/"comparison.html").write_text("\n".join(fragments),encoding="utf-8")
    (run/"comparison.md").write_text("\n".join(markdown),encoding="utf-8")
    (run/"comparison.json").write_text(json.dumps(comparison,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
