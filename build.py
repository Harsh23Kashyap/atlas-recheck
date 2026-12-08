from pathlib import Path
import base64,hashlib,json
ROOT=Path(__file__).resolve().parent;site=ROOT/'website';site.mkdir(exist_ok=True)
raw=(ROOT/'results/study.json').read_bytes();obj={'schema':1,'input':json.loads((ROOT/'study/inputs.json').read_text()),'result':json.loads(raw),'raw_sha256':hashlib.sha256(raw).hexdigest()};blob=(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode();(site/'study.json').write_bytes(blob)
sha=hashlib.sha256(blob).hexdigest();js=(ROOT/'src/app.js').read_text().replace('BUILD_SHA',sha).encode();name='app.'+hashlib.sha256(js).hexdigest()[:16]+'.js'
for f in site.glob('app.*.js'):f.unlink()
(site/name).write_bytes(js);sri='sha384-'+base64.b64encode(hashlib.sha384(js).digest()).decode();(site/'index.html').write_text((ROOT/'src/index.html').read_text().replace('<script src="app.js" defer>',f'<script src="{name}" integrity="{sri}" crossorigin="anonymous" defer>'));(site/'style.css').write_bytes((ROOT/'src/style.css').read_bytes());(site/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found — Atlas Recheck</title><main><h1>This page is not in the saved study.</h1><p><a href="/atlas-recheck/">Return to Atlas Recheck</a>.</p></main></html>\n')
if (ROOT/'NOTICE.md').exists():(site/'NOTICE.md').write_bytes((ROOT/'NOTICE.md').read_bytes())
print(json.dumps({'payload_bytes':len(blob),'payload_sha256':sha,'script':name},indent=2))
