from pathlib import Path
import csv
from decimal import Decimal as D
p=Path(__file__).resolve().parent
read=lambda name:list(csv.DictReader((p/name).open()))
rows=read('renewal_inputs.csv')
for basis in ['annual_proxy_usd_m','alternative_proxy_usd_m']:
    usd=sum(D(r[basis]) for r in rows if r[basis])
    print(basis,'million USD',usd)
    for price in map(D,['0.10','0.125','0.16','0.20']):
        result=usd/price+D('2.3175')*3
        print(price, 'sample', round(result,3),'plus 25M',round(result+25,3),'plus 50M',round(result+50,3))
for a,b in [(532,612),(613,674),(602,674)]:
    selected=[r for r in read('historical_withdrawals.csv') if a<=int(r['enacted_epoch'])<=b]
    total=sum(int(r['withdrawal_lovelace']) for r in selected)
    print(a,b,len(selected),D(total)/1000000,'ADA')
    if a==613: print('500M less enacted sample',D(500000000)-D(total)/1000000)
assert sum(D(r['working_2027_m_ada']) for r in read('allocation.csv'))==500
for cap in [245,450,500,520]: print('ceiling',cap,'net draw',cap-245,'closing',1448+245-cap)
