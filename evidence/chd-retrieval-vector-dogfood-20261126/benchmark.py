#!/usr/bin/env python3
"""Offline-model, isolated sqlite-vec retrieval plus actual Auger expansion."""
import array, hashlib, json, pathlib, sqlite3, subprocess, sys, time, urllib.request, xml.etree.ElementTree as ET
D=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(D/'deps'))
import sqlite_vec
CORPUS=pathlib.Path('/home/kara/auger/corpora/coding-hermes-director')
MODEL='nomic-embed-text:latest'
GOLD=json.loads((D/'gold.json').read_text())
DB=D/'benchmark.sqlite3'
if DB.exists(): raise SystemExit('Refusing to overwrite existing benchmark.sqlite3')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def embed(texts):
    payload=json.dumps({'model':MODEL,'input':texts,'truncate':True,'keep_alive':'5m'}).encode()
    req=urllib.request.Request('http://127.0.0.1:11434/api/embed',data=payload,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=300) as r: obj=json.load(r)
    out=obj['embeddings']
    if len(out)!=len(texts) or any(len(x)!=768 for x in out): raise ValueError('embedding dimension/count mismatch')
    return out
def packed(v): return array.array('f',v).tobytes()
def main():
    manifest=json.loads((CORPUS/'manifest.json').read_text())
    sources={b['id']:b['source'] for d in manifest['documents'] for b in d['blocks']}
    docs=[]
    for name in ['DESIGN.xml','9-multi-host.top.xml']:
        for e in ET.parse(CORPUS/name).getroot():
            if e.tag.rsplit('}',1)[-1]!='section': continue
            text=' '.join(''.join(e.itertext()).split())
            docs.append({'id':e.get('id'),'source':sources.get(e.get('id')),'xml':name,'text':text,'embedding_text':text[:3000]})
    ids={x['id'] for x in docs}
    assert all(x['target'] in ids for x in GOLD['scenarios'])
    (D/'pool.json').write_text(json.dumps(docs,indent=2)+'\n')
    conn=sqlite3.connect(DB); conn.enable_load_extension(True); sqlite_vec.load(conn); conn.enable_load_extension(False)
    conn.execute('create table documents (id text primary key, source text, xml text, content text)')
    conn.execute('create virtual table vectors using vec0(embedding float[768] distance_metric=cosine)')
    t=time.perf_counter()
    for start in range(0,len(docs),8):
        batch=docs[start:start+8]; embeddings=embed(['search_document: '+x['embedding_text'] for x in batch])
        for row,v in zip(batch,embeddings):
            cur=conn.execute('insert into documents values (?,?,?,?)',(row['id'],row['source'],row['xml'],row['text']))
            conn.execute('insert into vectors(rowid,embedding) values (?,?)',(cur.lastrowid,packed(v)))
        conn.commit()
    index_secs=time.perf_counter()-t
    records=[]
    for s in GOLD['scenarios']:
        t=time.perf_counter(); q=embed(['search_query: '+s['query']]); embed_ms=(time.perf_counter()-t)*1000
        t=time.perf_counter(); hits=conn.execute('select rowid,distance from vectors where embedding match ? and k = 5 order by distance',(packed(q[0]),)).fetchall(); db_ms=(time.perf_counter()-t)*1000
        hitrows=[]
        for rid,dist in hits:
            did,source=conn.execute('select id,source from documents where rowid=?',(rid,)).fetchone(); hitrows.append({'id':did,'source':source,'cosine_distance':dist})
        t=time.perf_counter(); cmd=['/home/kara/auger/.venv/bin/python','/home/kara/auger/auger.py','spec','assemble',str(CORPUS),'--id',hitrows[0]['id'],'--format','json','--measure']; p=subprocess.run(cmd,capture_output=True,text=True,timeout=120); expansion_ms=(time.perf_counter()-t)*1000
        if p.returncode: raise RuntimeError(p.stderr)
        assembled=json.loads(p.stdout); (D/('expansion-'+str(len(records)+1)+'.json')).write_text(p.stdout)
        returned=[b['id'] for b in assembled['blocks']]
        records.append({'query':s['query'],'target':s['target'],'rank':next((i+1 for i,h in enumerate(hitrows) if h['id']==s['target']),None),'hits':hitrows,'query_embedding_ms':embed_ms,'vector_query_ms':db_ms,'auger_expansion_wall_ms':expansion_ms,'auger_reported_ms':assembled['elapsed_ms'],'expanded_ids':returned,'expanded_count':len(returned),'expansion_contains_gold':s['target'] in returned,'stderr':p.stderr})
    conn.close()
    tags=json.load(urllib.request.urlopen('http://127.0.0.1:11434/api/tags',timeout=5)); model=next(x for x in tags['models'] if x['name']==MODEL)
    result={'schema':1,'gold_sha256':digest(D/'gold.json'),'script_sha256':digest(pathlib.Path(__file__)),'manifest_sha256':digest(CORPUS/'manifest.json'),'pool_files':{n:digest(CORPUS/n) for n in ['DESIGN.xml','9-multi-host.top.xml']},'model':model,'vector_db':'sqlite-vec '+sqlite_vec.__version__,'pool_size':len(docs),'index_seconds':index_secs,'embedding_truncation':'first 3000 characters; Ollama truncate=true','gold_scope':'one designated relevant block per query, not exhaustive','scenarios':records,'hit_at_1':sum(r['rank']==1 for r in records)/len(records),'hit_at_5':sum(r['rank'] is not None for r in records)/len(records),'expanded_gold_hit':sum(r['expansion_contains_gold'] for r in records)/len(records)}
    (D/'results.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps({k:v for k,v in result.items() if k not in ('scenarios','model')},indent=2)); print('ranks:',[r['rank'] for r in records])
if __name__=='__main__': main()
