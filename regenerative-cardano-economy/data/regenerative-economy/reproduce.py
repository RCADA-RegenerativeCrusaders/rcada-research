"""Reproduce public model arithmetic, not a ledger query or empirical forecast."""
from pathlib import Path
import csv, json, math, sys
p=Path(__file__).resolve().parent
read=lambda name:list(csv.DictReader((p/name).open(encoding='utf-8')))
m=json.loads((p/'model_inputs.json').read_text())
near=lambda a,b: math.isclose(float(a),float(b),rel_tol=0,abs_tol=0.00001)
ess=sum(float(r['monthly_usd_proxy'])*int(r['annual_months']) for r in read('essential_service_inputs.csv'))/1e6
assert near(ess,27.09682782153846)
print('Annual costed essential sample, USD M',ess)
dec=1-(m['epoch655_reserve_ada']/m['epoch636_reserve_ada'])**(1/19)
k=m['epoch635_treasury_addition_ada']/m['epoch635_reserve_ada']
r=m['epoch655_reserve_ada']*(1-dec)**(m['start_epoch']-655)
inflows={}; need={}
for y in range(2027,2031):
    amount=0
    for _ in range(m['annual_epochs']): amount+=k*r; r*=1-dec
    inflows[y]=(amount+m['annual_gross_fee_proxy_ada']*m['illustrative_treasury_share'])/1e6
    need[y]=ess*(1+m['annual_usd_cost_growth'])**(y-2027)/m['price_usd']
    print(y,'income',round(inflows[y],3),'annual essential service',round(need[y],3))
assert next(y for y in inflows if need[y]>inflows[y])==2028
assert next(y for y in inflows if ess/m['price_usd']>inflows[y])==2029
for path in ['repeat_500','illustrative_step_down','lower_actual_withdrawals_test','income_matched']:
    bal=m['opening_treasury_m']; rows=[r for r in read('transition_paths.csv') if r['path']==path]
    assert len(rows)==4
    for x in rows:
        y=int(x['year']); req=float(x['illustrative_requested_withdrawals_m']); actual=min(req,bal+inflows[y]); close=bal+inflows[y]-actual
        for field,value in [('opening_proxy_m',bal),('inflow_m',inflows[y]),('balance_feasible_withdrawals_m',actual),('closing_m',close),('costed_annual_essential_service_m',need[y]),('essential_annual_service_screen_gap_m',max(0,need[y]-actual))]: assert near(x[field],value),(path,y,field,x[field],value)
        bal=close
    print(path,round(bal,3))
rows=read('2030_affordability.csv'); assert len(rows)==105
for x in rows:
    price=float(x['price_usd']); cut=float(x['assumed_reduction_vs_2030_cost_proxy']); cap=float(x['illustrative_total_m']); usd=ess*(1+m['annual_usd_cost_growth'])**3; n=usd*(1-cut)/price; s=.4*cap
    for field,val in [('costed_essential_annual_service_m',n),('remaining_after_essential_sample_m',cap-n),('continuity_slice_m',s),('protected_slice_gap_m',max(0,n-s)),('required_cost_reduction_for_40pct_slice',max(0,1-s*price/usd)),('income_m',inflows[2030]),('full_use_net_draw_m',cap-inflows[2030])]: assert near(x[field],val),(field,x[field],val)
rows=read('dual_circle.csv'); assert sum(float(x['working_2027_m_ada']) for x in rows)==500; assert sum(float(x['illustrative_2030_percent']) for x in rows)==100
contracts=read('contract_comparisons.csv'); assert len(contracts)==6
print('Contract comparison USD M',sum(float(x['proposal_comparator']) for x in contracts)/1e6,sum(float(x['contract_total']) for x in contracts)/1e6)
case=json.loads((p/'case_study_evidence.json').read_text()); a={x['programme']:x for x in case['actions']}; assert all(x['anchor_blake2b_256']==x['captured_anchor_blake2b_256'] for x in a.values()); assert a['PRIME']['withdrawal_lovelace']==120000000*1000000
assert sum(x['value_lovelace'] for x in case['transactions'] if x['meaning'].startswith(('Project custody','Reserve custody')))==a['PRIME']['withdrawal_lovelace']
assert sum(x['value_lovelace'] for x in case['transactions'] if x['meaning']=='Supplier custody release')==118800000*1000000
assert next(x['value_lovelace'] for x in case['transactions'] if x['field']=='treasury_donation')==70346000000
assert 175-50==125 and 175-50-85==40
q=m['royalty_example']
for label,counts in q['counts'].items():
    cum=[0,0,0]; total=pv=0
    for y in range(1,9):
        rec=0
        for i,rev in enumerate(q['annual_qualifying_revenue_m_ada_per_project']):
            v=0 if y==1 else min(max(0,q['cap_per_award_multiple']-cum[i]),q['annual_rate']*rev); cum[i]+=v; rec+=v*counts[i]
        total+=rec; pv+=rec/(1+q['discount_rate'])**y
    print('Royalty',label,round(total,3),round(pv,3),round(10.5-pv,3)); assert near(total,{'downside':2.24,'base':3.92,'upside':6.72}[label])
assert near(sum(m['performance_example_m_ada'].values()),5)
assert near(m['strategy_kpi']['annual_transactions']*m['strategy_kpi']['average_fee_ada']/1e6,16.2)
print('All core checks passed: 16 path rows, 105 affordability cases, both Circles and selected case-study arithmetic.')
if '--equity' in sys.argv:
    import numpy as np
    e=m['equity_example']; rng=np.random.default_rng(e['seed']); n=e['simulations']; c=e['companies']
    for name,mix in e['mix'].items():
        cls=rng.choice(4,size=(n,c),p=mix)
        multiple=np.select([cls==i for i in range(4)],[rng.uniform(0,.3,(n,c)),rng.uniform(.5,2,(n,c)),rng.uniform(2,6,(n,c)),np.minimum(100,np.exp(rng.normal(np.log(10),.8,(n,c))))])
        gross=(multiple*(e['invested']/c)).sum(axis=1)*np.exp(rng.normal(-.125,.5,n))
        net=(np.minimum(gross,e['capital_first'])+(1-e['carry'])*np.maximum(gross-e['capital_first'],0))/e['commitment']
        avg=net.mean(); print('Equity',name,'mean terminal multiple',avg,'annualised mean equivalent',avg**(1/e['terminal_year'])-1)
        assert abs(avg-{'downside':.7922127553912542,'base':1.2648601810014692,'upside':1.85258234401103}[name])<.0001
