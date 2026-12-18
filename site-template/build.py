"""Build the RCADA research website from the canonical Markdown and released data.
Requires Python 3, markdown-it-py, beautifulsoup4. No network required to build.
Output: _site/ (allowlisted public static site). All model inputs remain in the published annexes.
"""
from pathlib import Path
from urllib.parse import quote, unquote
from collections import defaultdict
import csv, json, re, html, base64, shutil, hashlib
from markdown_it import MarkdownIt
from bs4 import BeautifulSoup, Comment
R=Path(__file__).resolve().parents[1]; B=R/'regenerative-cardano-economy'; A=B/'assets'; P=B/'publications'; T=R/'site-template'; O=R/'_site';
# Only replace the dedicated generated output directory; never follow a symlink.
if O.is_symlink(): raise RuntimeError('Output directory is a symlink')
if O.exists(): shutil.rmtree(O)
O.mkdir()
D1=B/'data/2027-budget-strategy'; D3=B/'data/regenerative-economy'
repo='https://github.com/RCADA-RegenerativeCrusaders/rcada-research'
meta={
 '2027-budget-strategy':('01','Protect the foundations. Make existing investment work harder.','Treasury capacity, funding priorities and the effect of changing ADA purchasing power.'),
 'treasury-funding-principles':('02','Protect · Invest · Reward · Regenerate','A practical approach to assessing treasury proposals, verifying delivery and creating enduring value for Cardano.'),
 'towards-a-regenerative-cardano-economy':('03','Treasury sustainability, strategic investment and performance-based funding','A strategy for protecting essential services today and building a more productive, sustainable Cardano economy by 2030.')}
E=lambda s:html.escape(str(s),quote=True)
rows=lambda p:list(csv.DictReader(p.open(newline='')))
def svg(name,w,h,body,desc):
 (A/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{E(desc)}"><title>{E(desc)}</title><style>text{{font-family:"DM Sans",Arial,sans-serif;fill:#e8edf5}}.kicker{{font-family:"Space Mono",monospace;font-size:12px;fill:#00dcc0}}.muted{{fill:#a8b8c8}}.metric{{font-family:"Space Mono",monospace;font-weight:700}}</style><rect width="{w}" height="{h}" rx="10" fill="#0d1623"/>{body}</svg>\n')
def txt(x,y,s,size=14,cls='',anchor='start'):
 return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" text-anchor="{anchor}">{E(s)}</text>'
def rect(x,y,w,h,c):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{c}"/>'
# Chart 1. Captured historical withdrawal sample, not live headroom.
h=rows(D1/'historical_withdrawals.csv'); periods=[(532,612,350),(613,674,500)];totals=[sum(int(r['withdrawal_lovelace']) for r in h if lo<=int(r['enacted_epoch'])<=hi)/1e12 for lo,hi,lim in periods];assert totals==[347.031507,457.395629]
b=txt(24,33,'CAPTURED WITHDRAWALS · MILLION ADA',12,'kicker')
for i,((lo,hi,lim),v) in enumerate(zip(periods,totals)):
 y=60+i*108;b+=txt(24,y,f'Epochs {lo}–{hi}: {v:.3f}M / {lim}M',17)+rect(24,y+14,560*lim/500,25,'#314251')+rect(24,y+14,560*v/500,25,'#70a99a')+txt(24,y+58,f'{v/lim*100:.1f}% of limit · {lim-v:.3f}M remaining in sample',13,'muted')
b+=txt(24,275,'Enactment-based sample, observed 17 December 2026.',12,'muted');svg('historical-ncl-utilisation.svg',610,294,b,'Captured historical enacted withdrawals: 347.031507M of 350M and 457.395629M of 500M ADA.')
# Chart 2. Annual essential service costs versus income from released transition table.
paths=rows(D3/'transition_paths.csv'); one=[x for x in paths if x['path']=='repeat_500']; assert len(one)==4
b=txt(24,30,'INCOME & ESSENTIAL SERVICE COSTS · MILLION ADA',12,'kicker');x0=55;y0=250;scale=190/300
for k in [0,100,200,300]:
 y=y0-k*scale;b+=f'<line x1="{x0}" y1="{y}" x2="590" y2="{y}" stroke="#344955"/>'+txt(45,y+4,k,11,'muted','end')
for i,r in enumerate(one):
 x=83+i*133;inc=float(r['inflow_m']);cost=float(r['costed_annual_essential_service_m']);
 for dx,val,col in [(0,inc,'#6691bf'),(42,cost,'#76b4a4')]:b+=rect(x+dx,y0-val*scale,37,val*scale,col)+txt(x+dx+18.5,y0-val*scale-7,f'{val:.0f}',12,'metric','middle')
 b+=txt(x+38,y0+24,r['year'],14,'','middle')
b+=rect(60,292,14,14,'#6691bf')+txt(81,304,'Illustrative income',13)+rect(291,292,14,14,'#76b4a4')+txt(312,304,'Annual essential sample',13)+txt(24,336,'Annual cost screen only; not a complete funding schedule.',12,'muted');svg('essential-services-coverage.svg',610,350,b,'Treasury income declines from 244M to 172M while the essential annual service cost sample rises from 217M to 237M between 2027 and 2030.')
# Chart 3. Compare the actual published mix by share, not different nominal budgets.
dual=rows(D3/'dual_circle.csv'); assert sum(float(r['working_2027_percent']) for r in dual)==100 and sum(float(r['illustrative_2030_percent']) for r in dual)==100
labels=['Continuity, security & resilience','Protocol engineering & innovation','Critical integrations','Developer tools & public goods','Commercial adoption & distribution','Applied research & emerging tech','Governance & coordination','Capital formation & investment','Conditional capacity']
b=txt(24,30,'2027 WORKING MIX vs 2030 STRATEGIC MIX',12,'kicker')+rect(24,45,14,14,'#6691bf')+txt(44,57,'2027',13)+rect(123,45,14,14,'#76b4a4')+txt(143,57,'2030',13)
for i,(r,l) in enumerate(zip(dual,labels)):
 y=84+i*51;b+=txt(24,y,l,13)
 for dy,key,col in [(7,'working_2027_percent','#6691bf'),(23,'illustrative_2030_percent','#76b4a4')]:
  v=float(r[key]);b+=rect(24,y+dy,v*9,12,col)+txt(32+v*9,y+dy+10,f'{v:g}%',11,'metric')
b+=txt(24,563,'Shares, not spending commitments; 2030 is not costed.',12,'muted');svg('dual-circle-comparison.svg',610,578,b,'Side-by-side shares of the working 2027 and illustrative 2030 funding mixes, derived from dual_circle.csv.')
# Interactive controls are tied to the released scenario table, not a new model.
sc=rows(D1/'budget_sensitivity.csv'); budget=[]
for price in [.10,.125,.16,.20]:
 for allowance in [0,25,50]:
  rr=[r for r in sc if float(r['price_usd'])==price and int(r['mithril_quarters'])==3 and float(r['uncosted_sensitivity_m'])==allowance and float(r['ceiling_m'])==500];assert len(rr)==2
  low,high=sorted(float(r['test_requirement_m']) for r in rr);budget.append(dict(price=price,allowance=allowance,low=low,high=high))
aff=[{k:float(v) for k,v in r.items() if k!='status'} for r in rows(D3/'2030_affordability.csv')];assert len(aff)==105

def options(vs,default,fmt=lambda x:str(x)):
 return ''.join(f'<option value="{v}"{" selected" if v==default else ""}>{E(fmt(v))}</option>' for v in vs)
def control(label,id,opts):return f'<label for="{id}">{E(label)}<select id="{id}">{opts}</select></label>'
def dataset(id,val):return f'<script type="application/json" id="{id}">{json.dumps(val,separators=(",",":"))}</script>'
widget_budget=f'''<section class="calculator" id="budget-calculator" aria-labelledby="budget-title"><div class="widget-kicker">Explore the assumptions</div><h3 id="budget-title">2027 funding sensitivity</h3><p>Compare the two IO cost estimates against the 500M ADA working ceiling, including three assumed Mithril quarters.</p><div class="control-grid">{control('ADA price (USD)','budget-price',options([.1,.125,.16,.2],.125,lambda x:f'${x:g}'))}{control('Allowance for unknown costs','budget-allowance',options([0,25,50],25,lambda x:f'{x}M ADA'))}</div><div class="metric-output" aria-live="polite"><strong id="budget-range">430.3–486.7M ADA</strong><span>Modelled total requirement</span></div><div class="scenario-bars"><div>Lower estimate <strong id="budget-low"></strong><div class="bar-track"><span id="budget-low-bar"></span><i style="left:76.923%"></i></div></div><div>Higher estimate <strong id="budget-high"></strong><div class="bar-track"><span id="budget-high-bar"></span><i style="left:76.923%"></i></div></div><div class="muted small">Dashed line: 500M ceiling · Bar scale: 0–650M ADA</div></div><p id="budget-gap" aria-live="polite"></p><button type="button" id="budget-reset">Reset assumptions</button><p class="muted small">17 December 2026 scenario data · Historical estimates, not quotations or a price forecast. Source: <a href="regenerative-cardano-economy/data/2027-budget-strategy/budget_sensitivity.csv">budget sensitivity CSV</a>.</p>{dataset('budget-data',budget)}</section>'''
# All 105 published affordability scenarios are selectable. No interpolated estimates.
widget_aff=f'''<section class="calculator" id="affordability-calculator" aria-labelledby="aff-title"><div class="widget-kicker">Explore the assumptions</div><h3 id="aff-title">Could the 2030 mix cover essential services?</h3><p>Compare the selected annual essential-service cost sample to an illustrative total allocation and its 40% continuity share. Essential work spans more than one category.</p><div class="control-grid">{control('ADA price (USD)','aff-price',options([.08,.1,.125,.16,.2,.25,.3],.125,lambda x:f'${x:g}'))}{control('Assumed reduction in costs','aff-cut',options([0,.15,.3],0,lambda x:f'{x*100:g}%'))}{control('Illustrative total allocation','aff-total',options([200,250,300,350,400],300,lambda x:f'{x}M ADA'))}</div><div class="metric-output" aria-live="polite"><strong id="aff-essential">236.9M ADA</strong><span>Annual essential-service cost sample</span></div><div class="calc-rows" aria-live="polite"><div><span>Remaining after whole sample</span><strong id="aff-remaining"></strong></div><div><span>40% continuity allocation</span><strong id="aff-slice"></strong></div><div><span>Whole-sample excess over continuity share</span><strong id="aff-gap"></strong></div><div><span>Projected annual inflow</span><strong id="aff-income"></strong></div></div><button type="button" id="aff-reset">Reset assumptions</button><p class="small muted">This is a conservative comparison, not the required continuity budget or a withdrawal schedule. Missing essential costs are excluded. Inflow is illustrative, not a forecast. Source: <a href="regenerative-cardano-economy/data/regenerative-economy/2030_affordability.csv">105 published scenarios</a>.</p>{dataset('aff-data',aff)}</section>'''
# The approved pilot model is derived directly from its canonical Markdown table.
md=(P/'treasury-funding-principles.md').read_text(); parts=[(n,int(a.replace(',','')),int(p),c) for (n,a,p),c in zip(re.findall(r'^\| (Base delivery|Independently measured outcomes|Exceptional performance|Independent audit and verification) \| ([\d,]+) ADA \| (\d+)% \|$',md,re.M),['#377e70','#76b4a4','#6691bf','#c2a566'])];assert sum(a for _,a,_,_ in parts)==5000000 and sum(p for _,_,p,_ in parts)==100 and len(parts)==4
widget_perf=f'''<section class="calculator" id="funding-calculator" aria-labelledby="calculator-title"><div class="widget-kicker">Explore the example</div><h3 id="calculator-title">Adjust the maximum funding</h3><p>The same illustrative split is applied to different programme sizes. This is not a proposed award or payment schedule.</p><label for="cap-input">Maximum programme funding (million ADA)</label><div class="control-row"><input type="range" min="1" max="20" step="0.5" value="5" id="cap-input"><output for="cap-input" id="cap-output">5.0M ADA</output></div><p class="muted small">Use the slider or arrow keys. The shares remain fixed.</p><div class="splitbar" aria-hidden="true">{''.join(f'<span style="width:{p}%;background:{c}">{p}%</span>' for _,_,p,c in parts)}</div><div class="calc-rows" aria-live="polite">{''.join(f'<div><span><i style="background:{c}"></i>{E(n)}</span><strong data-share="{p}">{a:,} ADA</strong></div>' for n,a,p,c in parts)}</div><button type="button" id="reset-cap">Reset to published example</button></section>'''
widgets={'performance-funding':widget_perf,'budget-sensitivity':widget_budget,'affordability':widget_aff}
renderer=MarkdownIt('commonmark',{'html':True}).enable('table'); css=(T/'research.css').read_text();js=(T/'research.js').read_text();template=(T/'article.html').read_text()
# Shared template: link to the local research library and original public source.
template=template.replace('href="'+repo+'/tree/main/regenerative-cardano-economy"','href="index.html"').replace('href="#top" onclick="window.scrollTo(0,0);return false"','href="#top"').replace('<body>','<body id="top">')
# Data files are available locally when using the full extracted package. Standalone article still reads offline.
for slug,(num,subtitle,deck) in meta.items():
 f=P/(slug+'.md');source=f.read_text();soup=BeautifulSoup(renderer.render(source),'html.parser');title=soup.h1.get_text();soup.h1.decompose();soup.h2.decompose();nav=[]
 for h in soup.find_all(['h2','h3']):
  ident=re.sub(r'[^a-z0-9]+','-',h.get_text().lower()).strip('-');h['id']=ident
  if h.name=='h2':nav.append((ident,h.get_text()))
 for link in soup.find_all('a',href=True):
  href=link['href'];
  if re.match(r'^(https?://|#|mailto:|ipfs:)',href):continue
  path=(f.parent/unquote(href.split('#')[0])).resolve();assert path.exists(),(slug,href);rel=path.relative_to(R).as_posix();link['href']=path.stem+'.html' if path.parent==P and path.stem in meta else quote(rel)
 for im in soup.find_all('img'):
  path=(f.parent/im['src']).resolve();assert path.exists(),path
  if path.name=='treasury-performance-example.svg':
   im.parent['class']='static-performance';cap=im.parent.find_next_sibling('p');
   if cap:cap['class']='static-performance'
  # Embed each figure as an independent image document. Inline SVG styles otherwise
  # leak into other charts (e.g. white labels on a pale background).
  mime={'svg':'image/svg+xml','png':'image/png'}[path.suffix.lstrip('.')]
  im['src']='data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode()
  im['class']='research-figure'
  if path.name in {'2030-regenerative-circle.svg','2027-funding-circle.png','treasury-transition-paths.svg'}:
   im.wrap(soup.new_tag('span',attrs={'class':'wide-figure','tabindex':'0','role':'region','aria-label':im.get('alt','Research figure')+' (scroll horizontally on small screens)'}))
 for table in soup.find_all('table'):
  wrap=soup.new_tag('div',attrs={'class':'table-scroll','tabindex':'0','role':'region','aria-label':'Research data table'});table.wrap(wrap)
 for c in soup.find_all(string=lambda s:isinstance(s,Comment) and 'rcada-widget:' in s):
  key=str(c).strip().split(':')[1];c.replace_with(BeautifulSoup(widgets[key],'html.parser'))
 # Link canonical Markdown on GitHub and the identical source in the release artifact.
 page=template;mapping={'TITLE':E(title),'SUBTITLE':E(subtitle),'DECK':E(deck),'CONTENTS':''.join(f'<a href="#{a}">{E(b)}</a>' for a,b in nav),'ARTICLE':str(soup),'CSS':css,'JS':js,'PUBLICATION':num,'MARKDOWN_URL':repo+'/blob/main/'+quote(f.relative_to(R).as_posix())}
 for k,v in mapping.items():page=page.replace('@@'+k+'@@',v)
 page=page.replace('Canonical Markdown ↗</a>','Canonical Markdown ↗</a><a href="'+quote(f.relative_to(R).as_posix())+'">Download source Markdown</a>')
 (O/(slug+'.html')).write_text(page)
# Landing page from the same template and document metadata.
links=''.join(f'<a class="publication-card" href="{slug}.html"><div class="eyebrow">PUBLICATION {num}</div><h2>{E((P/(slug+".md")).read_text().splitlines()[0][2:])}</h2><p>{E(sub)}</p><p class="muted">{E(deck)}</p><span class="read-link">Read publication →</span></a>' for slug,(num,sub,deck) in meta.items())
landing=f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>RCADA Research · Regenerative Cardano Economy</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&amp;family=DM+Sans:wght@300;400;500;600&amp;display=swap" rel="stylesheet"><style>{css}</style></head><body id="top"><header class="topbar"><div class="topinner"><a class="brand" href="index.html"><span class="wordmark">RCADA<span>.</span></span><span class="brandlabel">REGENERATIVE CRUSADERS<br>RESEARCH</span></a><nav><a href="{repo}">GitHub research ↗</a><a href="https://brolloks.github.io/rcada-drep-votes/">DRep votes ↗</a></nav></div></header><main class="wrap"><div class="preview-notice">RESEARCH EDITION <span>Evidence snapshot · 17 December 2026</span></div><header class="hero"><div class="eyebrow">INDEPENDENT DREP RESEARCH</div><h1>Regenerative Cardano Economy</h1><p class="deck">How can the resources available to Cardano today strengthen the economy of tomorrow?</p><p class="muted">The 2027 budget is the starting point. The three papers follow the challenge of protecting the network, explore how funding can create lasting value, and consider what a more regenerative Cardano economy could look like by 2030. Follow the evidence and explore the assumptions behind the research.</p></header><div class="publication-list">{links}</div><footer><strong>RCADA Research</strong><span>Research is distinct from formal voting decisions and stake pool operations.</span><a href="{repo}/tree/main/regenerative-cardano-economy">Research repository ↗</a></footer></main></body></html>''';(O/'index.html').write_text(landing)
# Publish only individually listed research files, not the repository or review tree.
listed=[line for line in (T/'public-files.txt').read_text().splitlines() if line and not line.startswith('#')]
assert len(listed)==len(set(listed)), 'Duplicate public paths'
for rel in listed:
 source=R/rel
 if not rel.startswith('regenerative-cardano-economy/') or '..' in Path(rel).parts or not source.is_file() or source.is_symlink() or not source.resolve().is_relative_to(B.resolve()):
  raise RuntimeError(f'Invalid public path: {rel}')
 target=O/rel; target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
(O/'.nojekyll').write_text('')
print('Built 3 publications and research landing page; copied',len(listed),'approved public source paths')
