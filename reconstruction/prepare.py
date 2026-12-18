"""Package a fresh offline kit from the released GitHub project and 153 folder scans.
Usage from the repository: python3 reconstruction/prepare.py PATH_TO_FOLDER_PDFS NEW_DIRECTORY
The release already contains all inputs needed by reconstruct.py, including the scans.
"""
from pathlib import Path
from base64 import b64encode
import json, sys, re, hashlib, shutil, subprocess
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

here=Path(__file__).resolve().parent
web=here.parent
scans=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2]).resolve()
dest.mkdir()
src=dest/'originals'
src.mkdir()
rec=dest/'recovery'
rec.mkdir()
def digest(b):
    return hashlib.sha256(b).hexdigest()
def compact(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def write(p,s):
    p.write_bytes(s.encode('utf-8'))

# Preserve the exact scan and OCR streams by referring to offsets in the verified originals.
# Save the remaining bytes of the dated PDFs literally, including their final citation sheets.
def recipe(source, pdf):
    end=0
    parts=[]
    for m in re.finditer(rb'\nstream\r?\n(.*?)\r?\nendstream',pdf,re.S):
        if len(m[1]) < 350:
            continue
        pos=source.find(m[1])
        if pos<0:
            continue
        parts.extend([b64encode(pdf[end:m.start(1)]).decode('ascii'),[pos,len(m[1])]])
        end=m.end(1)
    parts.append(b64encode(pdf[end:]).decode('ascii'))
    return parts

s=(web/'records.js').read_text(encoding='utf-8')
folders,rows=map(json.loads,s[len('const folders='):-1].split(', rows='))
ocr=json.loads((web/'text.js').read_text(encoding='utf-8')[len('window.ocr='):-1])
assert len(ocr)==len(rows)==2898 and len(folders)==153
write(rec/'folders.json',json.dumps(folders,ensure_ascii=False,indent=2)+'\n')
write(rec/'days.jsonl',''.join(compact(r)+'\n' for r in rows))
write(rec/'search.txt',''.join(r['date']+'\t'+t+'\n' for r,t in zip(rows,ocr)))
prev=None
with (rec/'pdf-parts.jsonl').open('w',encoding='ascii',newline='\n') as out:
    for r in rows:
        if prev!=r['i']:
            fr=folders[r['i']-1]
            source=(scans/fr['file']).read_bytes()
            assert digest(source)==fr['hash'],fr['file']
            (src/fr['file']).write_bytes(source)
            prev=r['i']
        if not r['filename']: continue
        pdf=(web/r['filename']).read_bytes()
        assert digest(pdf)==r['sha']
        parts=recipe(source,pdf)
        assert any(isinstance(x,list) for x in parts)
        out.write(compact([r['date'],parts])+'\n')
shutil.copytree(web/'positions',rec/'positions')
for name in ['hero.jpg', 'style.css', 'mark.svg', 'app.js', 'index.html', 'pdf.min.mjs', 'pdf.worker.min.mjs', 'pdfjs-license.txt', 'excerpts.js']:
    shutil.copyfile(web/name,rec/name)
for name in ['reconstruct.py','START-HERE.txt','CHATGPT-5.4.txt','FORMAT.txt','check.template']:
    shutil.copyfile(here/name,rec/name)
subprocess.run([sys.executable,str(rec/'reconstruct.py'),'assemble'],check=True)
archive=dest.with_suffix('.zip')
with ZipFile(archive,'x',ZIP_DEFLATED,compresslevel=6) as z:
    for file in sorted(dest.rglob('*')):
        if not file.is_file():continue
        z.write(file,file.relative_to(dest).as_posix(),compress_type=ZIP_STORED if file.suffix=='.pdf' else ZIP_DEFLATED)
print(archive.name,archive.stat().st_size)
