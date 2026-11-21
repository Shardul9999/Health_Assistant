"""Regenerate diagrams with Graphviz and charts with matplotlib.
Run in this directory: python make_figures.py
Requires `dot` on PATH and matplotlib. No application credentials are used.
"""
from pathlib import Path
import subprocess
import json

BASE=Path(__file__).resolve().parent
F=BASE/'figures'
COMMON='''graph [bgcolor="white", pad="0.18", nodesep="0.32", ranksep="0.48", fontname="Helvetica", fontsize=16];
node [shape=box, style="rounded,filled", fillcolor="#F4F6F8", color="#263746", penwidth=1.2, fontname="Helvetica", fontsize=15, margin="0.16,0.10"];
edge [color="#374957", arrowsize=0.7, fontname="Helvetica", fontsize=12];'''
diagrams={
'architecture':r'''digraph G { rankdir=TB;
ui [label="Browser\nReact + TypeScript\nChat, sources and history"];
auth [label="Clerk\nSign-in and JWT public keys"];
api [label="FastAPI service\nAuth / ownership / rate limit\nSafety -> retrieval -> generation"];
models [label="Hosted model services\nGemini embeddings\nGroq -> Gemini generation"];
db [shape=cylinder,label="PostgreSQL + pgvector\nDocuments and chunks\nSessions and messages"];
redis [shape=cylinder,label="Redis\nRequest timestamps"];
cli [label="Operator ingestion\nExtract -> clean -> chunk -> embed"];
ui -> api [label="JWT + request / SSE",dir=both];
api -> db [label="retrieve / persist",dir=both];
ui -> auth [label="sign in",constraint=false];
api -> auth [label="verify",style=dashed,constraint=false];
api -> models [label="text / vectors / answer",dir=both,constraint=false];
api -> redis [label="rate check",constraint=false];
cli -> db [label="source records",constraint=false];
cli -> models [label="chunks / vectors",dir=both,style=dashed,constraint=false];
{rank=same;ui;auth;}
{rank=same;api;models;}
{rank=same;db;redis;}
db -> cli [style=invis];
auth -> models [style=invis];
models -> redis [style=invis];
}''',
'workflow':r'''digraph G { rankdir=TB;
start [shape=oval,label="Authenticated, validated question"];
limit [shape=diamond,label="Within request\nlimit?",fillcolor="white"];
session [label="Resolve owned session\nCommit a newly created session"];
flag [shape=diamond,label="Emergency\nmatch?",fillcolor="white"];
fixed [label="Fixed escalation\nPersist; end",fillcolor="#FBEDED"];
retrieve [label="Embed question; retrieve top 5\nRetain similarity >= 0.65"];
context [shape=diamond,label="Accepted\ncontext?",fillcolor="white"];
refusal [label="Fixed no-context response\nAppend notice if applicable\nPersist; end",fillcolor="#FFF5DF"];
generate [label="Generate from question + context\nGroq; eligible fallback to Gemini"];
finish [label="Append educational notice if needed\nPersist final answer and provenance\nEmit done"];
error [label="Rate-limit error; end"];
failed [label="Unavailable error; end"];
start -> limit;
limit -> session [label="yes / Redis fail-open"];
limit -> error [label="no"];
session -> flag;
flag -> fixed [label="yes"];
flag -> retrieve [label="no"];
retrieve -> context;
context -> refusal [label="no"];
context -> generate [label="yes"];
generate -> finish [label="success"];
generate -> failed [label="attempts fail"];
{rank=same; flag; fixed;} {rank=same; context; refusal;}
}''',
'erdiagram':r'''digraph G { rankdir=TB;
node [shape=record,style=filled,fillcolor="#F4F6F8",fontname="Helvetica",fontsize=15];
doc [label="{DOCUMENT|PK id : UUID\l title : text\l source_url : text\l source_org : text\l license : text\l content_hash : unique\l ingested_at : timestamp\l}"];
chunk [label="{CHUNK|PK id : UUID\l FK document_id : UUID\l content : text\l embedding : vector(768)\l chunk_index : integer\l token_count : integer\l}"];
session [label="{SESSION|PK id : UUID\l clerk_user_id : text\l title : text\l deleted_at : timestamp?\l created_at : timestamp\l}"];
message [label="{MESSAGE|PK id : UUID\l FK session_id : UUID\l role / content : text\l retrieved_chunk_ids : UUID[]?\l llm_provider : text?\l latency_ms : integer?\l was_red_flag : boolean\l created_at : timestamp\l}"];
user [shape=box,label="Clerk subject\nExternal identity (not a table)"];
doc -> chunk [label="1 to many\nFK enforced"];
user -> session [label="ownership key",style=dashed];
session -> message [label="1 to many\nFK enforced"];
message -> chunk [label="logical audit IDs\nno FK constraint",style=dashed];
{rank=same;doc;session;} 
}''',
'usecase':r'''graph G { rankdir=LR;
node [shape=ellipse];
user [shape=box,fillcolor="white",label="User"];
operator [shape=box,fillcolor="white",label="Operator"];
identity [shape=box,fillcolor="white",label="Clerk"];
providers [shape=box,fillcolor="white",label="Model providers"];
subgraph cluster_system {label="Health Assistant system boundary";color="#6D7A84";
signin [label="Authenticate"];
ask [label="Ask a health-information question\nExplanation / refusal / escalation"];
cite [label="Inspect source citations"];
history [label="Read and soft-delete sessions"];
stop [label="Stop active response"];
ingest [label="Ingest vetted source files\n(command-line tooling)"];
eval [label="Run tests and benchmarks\n(command-line tooling)"];
}
user -- signin;user -- ask;user -- cite;user -- history;user -- stop;
operator -- ingest;operator -- eval;
signin -- identity;
ask -- providers [label="embedding / generation\nwhen gates permit"];
ingest -- providers [label="embedding"];
}'''
}
for name,source in diagrams.items():
    # Inject common settings immediately after the opening brace.
    source=source.replace('{','{\n'+COMMON+'\n',1)
    p=F/f'{name}.dot';p.write_text(source)
    subprocess.run(['dot','-Tpdf',str(p),'-o',str(F/f'{name}.pdf')],check=True)
    subprocess.run(['dot','-Tpng','-Gdpi=180',str(p),'-o',str(F/f'{name}.png')],check=True)
print('Generated four diagrams (editable DOT, vector PDF, PNG).')
