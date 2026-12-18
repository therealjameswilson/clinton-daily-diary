"""Generate OCR word coordinates from the released daily scans. Used only during publication.
Run from the repo with PyMuPDF available. The standalone recovery uses the precomputed files.
"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import base64,json,re,collections
import pymupdf
web=Path(__file__).resolve().parents[1]
def compact(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def text_parts(row):
    if not row['filename']:return '',[]
    segments=[];raw=[]
    with pymupdf.open(web/row['filename']) as doc:
        for n,k in enumerate(row['types']):
            if k not in 'DA':continue
            p=doc[n]
            chars=[];pieces=[]
            for block in p.get_text('rawdict',flags=pymupdf.TEXTFLAGS_TEXT)['blocks']:
                for line in block.get('lines',[]):
                    for span in line['spans']:
                        for c in span['chars']:
                            pieces.append(c['c'])
                            chars.extend([c['bbox']]*len(c['c']))
                    pieces.append(' ');chars.append(None)
            page=''.join(pieces)
            raw.append(' '.join(page.split()))
            width,height=p.rect.width,p.rect.height
            packed=bytearray()
            def unit(x):
                return max(0,min(4095,round(x*4095)))
            for m in re.finditer('[a-zA-Z0-9]+',page):
                boxes=chars[m.start():m.end()]
                x0,y0,x1,y1=zip(*boxes)
                box=(min(x0),min(y0),max(x1),max(y1))
                if p.rotation:box=tuple(pymupdf.Rect(box)*p.rotation_matrix)
                l,t,r,b=box
                v=unit(l/width)<<36 | unit(t/height)<<24 | unit(r/width)<<12 | unit(b/height)
                packed.extend(v.to_bytes(6,'big'))
            if packed:segments.append([n+1,base64.b64encode(packed).decode()])
    return ' '.join(raw),segments
if __name__=='__main__':
    src=(web/'records.js').read_text(encoding='utf8')
    days=json.loads(src.split(', rows=')[1][:-1])
    expected=json.loads((web/'text.js').read_text(encoding='utf8').split('=',1)[1][:-1])
    out=web/'positions';out.mkdir(exist_ok=True)
    months=collections.defaultdict(dict); mismatches=0; texts=[]
    with ProcessPoolExecutor(5) as pool:
        for r,target,(s,parts) in zip(days,expected,pool.map(text_parts,days,chunksize=12)):
            result=' '.join(re.findall('[a-z0-9]+',s.lower()))
            if result!=target:
                mismatches+=1
                if mismatches<8:
                    diff=next((i for i,(a,b) in enumerate(zip(result,target)) if a!=b),min(len(result),len(target)))
                    print(r['date'],diff,target[max(0,diff-18):diff+35],result[max(0,diff-18):diff+35],flush=True)
            assert sum(len(q[1])//8 for q in parts)==len(re.findall('[a-zA-Z0-9]+',s)),r['date']
            if parts:months[r['date'][:7]][r['date']]=parts
            texts.append(s)
    for month,data in months.items():
        (out/(month+'.js')).write_text('window.diaryMap["'+month+'"]='+compact(data)+';',encoding='utf8')
    (web/'excerpts.js').write_text('window.excerpts='+compact(texts)+';',encoding='utf8')
    print('Months:',len(months),'Differences:',mismatches,'Days:',sum(map(len,months.values())))
