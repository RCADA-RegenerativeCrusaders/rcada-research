"""Validate the static output before it can be uploaded to Pages."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
from bs4 import BeautifulSoup
import hashlib, json, base64
R=Path(__file__).resolve().parents[1]; O=R/'_site'; T=R/'site-template'
listed={x for x in (T/'public-files.txt').read_text().splitlines() if x and not x.startswith('#')}
htmls={'index.html','2027-budget-strategy.html','treasury-funding-principles.html','towards-a-regenerative-cardano-economy.html'}
actual={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()}
assert actual==listed|htmls|{'.nojekyll'}, (actual-(listed|htmls|{'.nojekyll'}),(listed|htmls|{'.nojekyll'})-actual)
assert not any(p.is_symlink() for p in O.rglob('*'))
for rel in listed: assert (O/rel).read_bytes()==(R/rel).read_bytes(),rel
count=0
for name in sorted(htmls):
 p=O/name; soup=BeautifulSoup(p.read_text(),'html.parser'); ids=[x['id'] for x in soup.select('[id]')]
 assert len(ids)==len(set(ids)),(name,'duplicate IDs')
 # Figures must be independent image documents so embedded SVG CSS cannot leak into other charts.
 assert not soup.select('svg.research-figure'),(name,'inline SVG figure')
 for image in soup.select('img.research-figure'):
  assert image.get('alt','').strip(),(name,'missing figure description')
  mime,encoded=image['src'].split(',',1)
  assert mime in {'data:image/png;base64','data:image/svg+xml;base64'},(name,'unexpected figure source')
  assert base64.b64decode(encoded,validate=True),(name,'empty embedded figure')
 assert 'EDITORIAL & DESIGN PREVIEW' not in soup.get_text() and 'Not yet approved or published' not in soup.get_text()
 for a in soup.select('a[href]'):
  url=urlsplit(a['href'])
  if url.scheme or url.netloc: continue
  target=(p.parent/unquote(url.path)).resolve() if url.path else p
  assert target.is_relative_to(O.resolve()) and target.is_file(),(name,a['href'])
  if url.fragment: assert BeautifulSoup(target.read_text(),'html.parser').find(id=unquote(url.fragment)),(name,a['href'])
  count+=1
 if name=='2027-budget-strategy.html': assert len(json.loads(soup.find(id='budget-data').string))==12
 if name=='towards-a-regenerative-cardano-economy.html': assert len(json.loads(soup.find(id='aff-data').string))==105
 if name=='treasury-funding-principles.html': assert sum(int(x['data-share']) for x in soup.select('[data-share]'))==100
print(f'Validated {len(actual)} site files, {len(listed)} source copies and {count} local link targets; 12 + 105 scenarios and funding shares.')
