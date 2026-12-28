"""Independent finite-sum and spacing audit. Run from any working directory."""
import argparse,csv,hashlib,io,json,math,statistics as st
from decimal import Decimal as D, localcontext
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'research'
PI=D('3.1415926535897932384626433832795028841971693993751')
SETS={'zeros1':(0,100000,100000),'zeros6':(1000000,100000,2001052),'zeros_ht':(0,10000,10000)}
LAGS=[2,3,5,7,11,13,17,19,23,29,31,37]
def require(check,msg):
    if not check: raise ValueError(msg)
def group(x):
    for q in range(2,math.isqrt(x)+1):
        if x%q==0:
            y=x
            while y%q==0: y//=q
            return ('power',q) if y==1 else ('other',0)
    return 'prime',x

def load(name):
    file=ROOT/'paper1'/(name+'.txt')
    offset=0
    if name=='zeros_ht':
        with file.open() as fh:
            header=fh.readline()
            require(header.startswith('Values of gamma - 267653395647,'),'unexpected offset')
        offset=267653395647
    g=np.loadtxt(file,skiprows=9 if offset else 0)
    require(len(g)==SETS[name][2] and np.all(np.diff(g)>0) and np.isfinite(g).all(),'bad data '+name)
    return g,offset

def series(g,offset):
    # Reduce the common large phase in decimal before evaluating individual residuals.
    rows=[]
    for x in range(2,120):
        with localcontext() as ctx:
            ctx.prec=46
            phase=float((D(offset)*D(x).ln())%(2*PI)) if offset else 0.
        k,q=group(x)
        y=-2/math.sqrt(x)*math.fsum(math.cos(phase+float(t)*math.log(x)) for t in g)
        fit=(g[-1]-g[0])*math.log(q)/(math.pi*x) if q else 0.
        rows.append(dict(x=x,group=k,f=y,expected=fit))
    return rows

def summary(rows):
    groups={k:[r['f'] for r in rows if r['group']==k] for k in ['prime','power','other']}
    a=groups['prime']; b=groups['power']+groups['other']
    sd=math.sqrt(sum((len(z)-1)*st.variance(z) for z in (a,b))/(len(a)+len(b)-2))
    err=[r['f']-r['expected'] for r in rows]
    return dict(prime=st.mean(a),composite=st.mean(b),power=st.mean(groups['power']),other=st.mean(groups['other']),
        counts=[len(z) for z in groups.values()],positive=[sum(y>0 for y in z) for z in groups.values()],
        d=(st.mean(a)-st.mean(b))/sd,mae=st.mean(map(abs,err)),max_error=max(map(abs,err)))

def lag(g):
    # A global scale on gaps or the predictor cancels from the Pearson coefficient.
    u=np.diff(g); u-=u.mean()
    a=[float(np.sum(u[k:]*u[:-k])/(len(u)-k)) for k in LAGS]
    b=[math.log(k)**2/k for k in LAGS]
    return st.correlation(a,b),a,b

def compute():
    hashes={line.split()[1]:line.split()[0] for line in (ROOT/'DATA_SHA256.txt').read_text().splitlines()}
    require(set(hashes)=={'paper1/'+k+'.txt' for k in SETS},'hash manifest')
    for k,v in hashes.items(): require(hashlib.sha256((ROOT/k).read_bytes()).hexdigest()==v,'hash '+k)
    require([group(i) for i in [2,4,8,9,12,49,59]]==[('prime',2),('power',2),('power',2),('power',3),('other',0),('power',7),('prime',59)],'classification')
    result={}
    for name,(start,n,total) in SETS.items():
        raw,off=load(name)
        if name=='zeros1': first=raw.copy()
        if name=='zeros6': require(np.array_equal(first,raw[:len(first)]),'overlap mismatch')
        g=raw[start:start+n]
        rows=series(g,off)
        r,a,b=lag(raw)
        loo=[st.correlation(a[:i]+a[i+1:],b[:i]+b[i+1:]) for i in range(len(a))]
        blocks=[lag(z)[0] for z in np.array_split(g,10)]
        result[name]=dict(n=n,start=start,total=total,offset=off,low=float(g[0]+off),high=float(g[-1]+off),
            base=summary(rows[:58]),extra=summary(rows[58:]),rows=rows,full_r=r,window_r=lag(g)[0],
            omit_r=loo,block_r=blocks,lag_a=a)
    return result

def rounded(x):
    return json.loads(json.dumps(x),parse_float=lambda v:round(float(v),8))
def export(data):
    f=io.StringIO()
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['dataset','x','group','f','landau_reference','residual'])
    for name,d in data.items():
        for r in d['rows']:w.writerow([name,r['x'],r['group'],r['f'],r['expected'],round(r['f']-r['expected'],8)])
    return {'results.json':json.dumps(data,indent=2,allow_nan=False)+'\n','values.csv':f.getvalue(),
            'results.js':'window.NEXCORE_RESULTS='+json.dumps(data,separators=(',',':'),allow_nan=False)+';\n'}
def close(a,b,path=''):
    if isinstance(a,(dict,list)):
        require(type(a)==type(b) and len(a)==len(b),path)
        for k in (a if isinstance(a,dict) else range(len(a))):close(a[k],b[k],path+'/'+str(k))
    elif isinstance(a,float): require(math.isclose(a,b,rel_tol=1e-9,abs_tol=2e-6),path)
    else:require(a==b,path)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    data=rounded(compute())
    if args.write:
        for k,v in export(data).items():(OUT/k).write_text(v,encoding='utf8',newline='\n')
    saved=json.loads((OUT/'results.json').read_text())
    close(data,saved)
    for k,v in export(saved).items():require((OUT/k).read_text(encoding='utf8')==v,'stale '+k)
    for name,d in data.items():
        print(name,'PASS',d['base'],d['extra']['positive'],d['full_r'],d['window_r'],min(d['omit_r']),max(d['omit_r']),min(d['block_r']),max(d['block_r']))
