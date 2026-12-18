"""Clinton Daily Diary v1.2, offline recovery. Python 3.8+ standard library only.
Read START-HERE.txt before use. Rebuilds go into a NEW directory, never over an existing copy.
"""
from pathlib import Path
import sys, hashlib, json, base64, csv, io, datetime, shutil, html, re
from collections import Counter

rec=Path(__file__).resolve().parent
root=rec.parent
manifest='SHA256SUMS.txt'
def require(condition,message):
    if not condition:
        raise ValueError(message)
def get(p):
    return p.read_text(encoding='utf-8')
def put(p,s):
    p.write_bytes(s.encode('utf-8'))
def js(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def sha(b):
    return hashlib.sha256(b).hexdigest()
def sha_file(path):
    with path.open('rb') as fp:
        h=hashlib.sha256()
        for block in iter(lambda:fp.read(1024*1024),b''):
            h.update(block)
        return h.hexdigest()
def files(base):
    return sorted(p for p in base.rglob('*') if p.is_file() and p!=base/manifest and '__pycache__' not in p.parts and p.name not in ['.DS_Store','Thumbs.db','desktop.ini'])
def verify(base,only_inputs=False):
    lines=get(base/manifest).splitlines()
    checked=set()
    errors=[]
    for line in lines:
        hash_value,rel=line.split('  ',1)
        if only_inputs and not rel.startswith(('recovery/','originals/')):continue
        path=base/rel
        require(base in path.resolve().parents and rel not in checked,'Invalid manifest entry '+rel)
        if not path.is_file(): errors.append('Missing '+rel)
        elif sha_file(path)!=hash_value: errors.append('Changed '+rel)
        checked.add(rel)
    require(len([x for x in checked if x.startswith('originals/')])==153,'Incomplete source manifest')
    if not only_inputs:
        require(sum(s.startswith('pdf/') for s in checked)==2546 and {'index.html','BROWSE.html','provenance.csv','CHECK.html'}<=checked,'Incomplete site manifest')
    require(not errors,'\n'.join(errors[:20])+'\nFiles needing attention: '+str(len(errors)))
    print('PASS. Verified',len(checked),'files against SHA256SUMS.txt.')
def unpack(source,parts):
    for part in parts:
        if isinstance(part,list):
            offset,length=part
            require(0<=offset<offset+length<=len(source),'Invalid source range')
            yield source[offset:offset+length]
        else:
            yield base64.b64decode(part,validate=True)
def csv_index(base,days,folders):
    buf=io.StringIO(newline='')
    w=csv.writer(buf)
    w.writerow(['Date','Record type','Source note (folder only for gaps)','OA/ID','Folder','NAID','Catalog','Folder PDF','PDF pages','Daily PDF','Editorial note','Related catalog record','SHA-256 of daily PDF','SHA-256 of folder PDF'])
    catalog='https://catalog.archives.gov/id/'
    for r in days:
        fr=folders[r['i']-1]
        w.writerow([r['date'],r['kind'],r['source'],fr['cf'],fr['title'],fr['naid'],catalog+str(fr['naid']),fr['url'],r['range'],r['filename'],r['note'],catalog+str(r['ref']) if r['ref'] else '',r.get('sha',''),fr['hash']])
    put(base/'provenance.csv','\ufeff'+buf.getvalue())
def make_pdfs(base,days,folders):
    prev=None
    total=0
    with (rec/'pdf-parts.jsonl').open(encoding='ascii') as instructions:
        for row in days:
            if prev!=row['i']:
                prev=row['i']
                fr=folders[prev-1]
                filename=fr['file']
                require(re.fullmatch(r'[A-Za-z0-9-]+\.pdf',filename),filename)
                source=(base/'originals'/filename).read_bytes()
                require(sha(source)==fr['hash'],'Check original '+filename)
            if row['kind']=='Gap':
                require(not row['filename'],'Unexpected scan for gap')
                continue
            key,pieces=json.loads(next(instructions))
            require(key==row['date'] and row['filename']=='pdf/'+key[:4]+'/Clinton-'+key+'.pdf','Date mismatch '+key)
            pdf=b''.join(unpack(source,pieces))
            require(sha(pdf)==row['sha'] and len(pdf)==row['size'],'PDF mismatch for '+key)
            target=base/row['filename']
            target.parent.mkdir(exist_ok=True,parents=True)
            target.write_bytes(pdf)
            total+=1
        require(not instructions.readline(),'Additional PDF records')
    require(total==2546,'Incorrect number of PDFs')
    print('Restored and verified',total,'dated PDFs using',prev,'original folders.')
def make_plain(base,days,folders):
    esc=html.escape
    head='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Clinton Daily Diary | Plain index</title>
<style>body{color:#112e4e;max-width:860px;padding:24px 6%;margin:auto;font:17px/1.55 Georgia,serif}a{color:#144e82}h1{font-size:2.25em}h2{border-bottom:2px solid #b99a60;padding-top:1.1em}article{padding:8px 0 24px;border-bottom:1px solid #ccd6e0}h3{margin-bottom:4px}p{margin:.6em 0}nav,small{font:16px/1.8 Arial,sans-serif}nav a{display:inline-block;margin-right:1em}strong{color:#885112}article:target{background:#fffae9}header{border-top:5px solid #14365a}</style>
<header id="top"><h1>Clinton Daily Diary</h1></header>
<p>Plain index · FOIA 2013-0549-F · January 1993 to December 2000</p>
<nav><a href="index.html">Searchable site</a><a href="provenance.csv">Source notes CSV</a><a href="recovery/search.txt">Search text</a><a href="START-HERE.txt">Help</a></nav>
<p>Choose a month or use Find (Ctrl+F or Command+F) for a date such as 1993-01-20. Select and copy the line beginning with “Source”. Folder references for gaps do not establish an item. Page numbers refer to the original folder PDF.</p>'''
    output=[head]
    for year in range(1993,2001):
        output.append('<nav><b>'+str(year)+'</b> &nbsp; '+''.join('<a href="#%04d-%02d">%s</a>'%(year,n,name) for n,name in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(),1))+'</nav>')
    month=None
    for r in days:
        d=r['date']
        if month!=d[:7]:
            month=d[:7]
            output.append('<h2 id="'+month+'">'+esc(r['title'].split()[0])+' '+d[:4]+'</h2><a href="#top">All months</a>')
        fr=folders[r['i']-1]
        links='<a href="originals/'+fr['file']+('#page='+str(r['pages'][0]) if r['pages'] else '')+'">Original folder</a> · NAID '+str(fr['naid'])
        if r['filename']:
            links='<a href="'+r['filename']+'">Dated PDF</a> · '+links+' · Original pages '+esc(r['range'])
        note='<p><strong>'+esc(r['note'])+'</strong></p>' if r['note'] else ''
        output.append('<article id="'+d+'"><h3>'+d+' · '+esc(r['title'])+' · '+esc(r['kind'])+'</h3>'+note+'<p>'+esc(r['source'])+'</p><small>'+links+'</small></article>')
    put(base/'BROWSE.html','\n'.join(output)+'\n</html>\n')
def make_site(base,days,folders):
    text=[]
    for line in get(rec/'search.txt').splitlines():
        key,t=line.split('\t',1)
        require(key==days[len(text)]['date'],'OCR order mismatch')
        text.append(t)
    require(len(text)==len(days),'Missing OCR rows')
    page=get(rec/'index.html')
    art=base64.b64encode((rec/'hero.jpg').read_bytes()).decode('ascii')
    css=':root{--archive-art:url(data:image/jpeg;base64,'+art+')}\n'+get(rec/'style.css').replace('url(hero.jpg)','var(--archive-art)')
    page=page.replace('<link rel="icon" href="mark.svg"><link rel="stylesheet" href="style.css">','<style>'+css+'</style>')
    page=page.replace('src="mark.svg"','src="data:image/svg+xml;base64,'+base64.b64encode((rec/'mark.svg').read_bytes()).decode('ascii')+'"')
    page=page.replace('<script defer src="records.js"></script><script defer src="app.js"></script>','')
    page=page.replace('<head>','''<head>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline' 'self' file:; img-src data: blob:; font-src data: blob:; frame-src 'self' file:; connect-src 'none'; base-uri 'none'; form-action 'none'">''')
    page=page.replace('<body>','<body><noscript><p class="wrap"><a href="BROWSE.html">Open the plain index. No JavaScript required.</a></p></noscript>')
    page=page.replace('<div id="list"></div>','<div id="list"><p><a href="BROWSE.html">Open the plain index</a></p></div>')
    page=page.replace('href="#download"','href="BROWSE.html"').replace('aria-label="Download project"','aria-label="Plain index"').replace('<span data-icon="download"></span><span>Download<span class="wide"> project</span></span>','<span data-icon="book"></span>Plain index')
    page=re.sub('<dialog id="downloadDialog".*?</dialog>','',page,flags=re.S)
    page=re.sub('<div class="links">.*?</div>', '<div class="links"><a href="BROWSE.html">Plain index</a><a href="CHECK.html">Check files</a><a href="START-HERE.txt">Offline help</a></div>',page,flags=re.S)
    page=page.replace('Related catalog links point to other releases.','Related catalog numbers identify other releases. All 153 original folders in this release are included locally.')
    app=get(rec/'app.js')
    app=app.replace("const offline=location.protocol==='file:'","const offline=true")
    app=app.replace("const catalog=id=>'https://catalog.archives.gov/id/'+id","const catalog=id=>'NAID '+id")
    app=app.replace('const external=(url,label)=>','const external=(url,label)=>url.startsWith("NAID ")?(label==="Related record"?url:label):')
    app=app.replace('external(fr.url+', 'external("originals/"+fr.file+')
    app=app.replace("if(hash==='about'||hash==='download')","if(hash==='about')")
    app=app[:app.index('if(offline){\n $(\'download\')')]+app[app.index("window.addEventListener('hashchange'"):]
    app=app[:app.index('async function bytesFor')]+app[app.index('let pdf,lib'):]
    app=app[:app.index(' }else{\n  const [module,bytes]')]+app[app.index(' }\n return m.getDocument'):]
    excerpts=get(rec/'excerpts.js')
    require(len(json.loads(excerpts.split('=',1)[1][:-1]))==len(text),'Missing excerpts')
    script='const folders='+js(folders)+',rows='+js(days)+';window.ocr='+js(text)+';\n'+excerpts+'\n'+app
    require('</script' not in script.lower() and 'fetch(' not in script and 'import(' not in script,'Unexpected runtime dependency')
    page=page.replace('</body>','<script>\n'+script+'\n</script></body>')
    require('href="http' not in page and 'src="http' not in page,'External link remains')
    put(base/'index.html',page)
def viewer_files(base):
    # A browser opened on file:// can load local classic scripts without fetch or module imports.
    viewer=base/'viewer'
    viewer.mkdir(exist_ok=True)
    for name,local in [('pdf.min.mjs','pdf.js'),('pdf.worker.min.mjs','worker.js')]:
        src=get(rec/name)
        require('export{' in src,'Unexpected PDF.js build')
        code=src.rsplit('export{',1)[0].replace('import.meta.url','document.baseURI')
        put(viewer/local,"// Modified for local use in Clinton Daily Diary. Classic script with module exports removed and local base URI.\n;(function(){'use strict';\n"+code+"\n})();\n")
    shutil.copyfile(rec/'pdfjs-license.txt',viewer/'pdfjs-license.txt')
    shutil.copytree(rec/'positions',base/'positions',dirs_exist_ok=True)
    require(len(list((base/'positions').glob('*.js')))==96,'Missing word positions')
    for path in (base/'pdf').glob('*/*.pdf'):
        key=path.stem[-10:]
        data=base64.b64encode(path.read_bytes()).decode('ascii')
        put(viewer/(key+'.js'),'window.localPDFs["'+key+'"]="'+data+'";')
def assemble(base):
    folders=json.loads(get(rec/'folders.json'))
    days=[json.loads(line) for line in get(rec/'days.jsonl').splitlines()]
    require(len(folders)==153 and len(days)==2898,'Unexpected coverage')
    require(Counter(r['kind'] for r in days)=={'Diary':2506,'No records slip':34,'FOIA marker':4,'Date conflict':2,'Gap':352},'Unexpected entry counts')
    for i,r in enumerate(days):
        require(r['date']==str(datetime.date(1993,1,20)+datetime.timedelta(days=i)),'Dates out of order')
    make_pdfs(base,days,folders)
    csv_index(base,days,folders)
    make_plain(base,days,folders)
    make_site(base,days,folders)
    viewer_files(base)
    for name in ['START-HERE.txt','CHATGPT-5.4.txt']:
        shutil.copyfile(rec/name,base/name)
    hashes={p.relative_to(base).as_posix():sha_file(p) for p in files(base) if p!=base/'CHECK.html'}
    put(base/'CHECK.html',get(rec/'check.template').replace('EXPECTED_HASHES',js(hashes)))
    hashes['CHECK.html']=sha_file(base/'CHECK.html')
    put(base/manifest,''.join(hashes[k]+'  '+k+'\n' for k in sorted(hashes)))
    verify(base)
def main():
    if sys.argv[1:]==['verify']:
        verify(root)
    elif sys.argv[1:]==['assemble'] and not (root/manifest).exists() and not (root/'pdf').exists() and not (root/'index.html').exists():
        assemble(root)
    elif len(sys.argv)==3 and sys.argv[1]=='rebuild':
        target=Path(sys.argv[2]).expanduser().resolve()
        require(not target.exists() and root not in target.parents,'Choose a new folder outside the current kit.')
        verify(root,True)
        target.mkdir(parents=True)
        for name in ['originals','recovery']:
            shutil.copytree(root/name,target/name,ignore=shutil.ignore_patterns('__pycache__','.DS_Store','Thumbs.db','desktop.ini'))
        assemble(target)
        require((target/manifest).read_bytes()==(root/manifest).read_bytes(),'Rebuilt manifest differs. Compare folders before using.')
        print('Original and restored manifests match. Open',target/'index.html')
    else:
        sys.exit('Usage: python reconstruct.py verify | rebuild NEW_DIRECTORY')
if __name__=='__main__':
    try: main()
    except Exception as exc: sys.exit('STOP. '+str(exc))
