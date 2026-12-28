"""Reproduce the three f(x) samples and the full-series lag correlations."""
from pathlib import Path
import sys,io,contextlib
import numpy as np
root=Path(__file__).resolve().parent/'paper1'
sys.path.insert(0,str(root/'scripts'))
import fx_analysis as f
def check():
    import hashlib
    for line in (root.parent/"DATA_SHA256.txt").read_text().splitlines():
        digest, filename = line.split()
        if hashlib.sha256((root.parent/filename).read_bytes()).hexdigest() != digest:
            raise ValueError("Data checksum mismatch: "+filename)
    np.testing.assert_allclose(f.cohen_d([1,3],[3,5]),-np.sqrt(2))
    np.testing.assert_allclose(f.load_zeros(root/'zeros_ht.txt',1,1),[267653395649.36237],rtol=0,atol=.0001)
    p=np.array(sorted(x for x in f.PRIMES if x<=37))
    for name,start,n,target in [('zeros1',0,100000,[4087.3123,343.0841,2.53911,.68467]),('zeros6',1000000,100000,[2978.8433,250.923,2.53878,.45089]),('zeros_ht',0,10000,[139.42865,11.48158,2.54900,.51133])]:
        path=root/(name+'.txt')
        g=f.load_zeros(path,start,n)
        with contextlib.redirect_stdout(io.StringIO()):
            a=f.analyze(g,name)
        d=np.diff(f.load_zeros(path,count=3000000))
        d-=d.mean()
        r=np.corrcoef([np.mean(d[:-i]*d[i:]) for i in p],np.log(p)**2/p)[0,1]
        actual=[a['mu_prime'],a['mu_comp'],a['cohen_d'],r]
        np.testing.assert_equal([len(g),a['pos'],a['total_primes']],[n,17,17])
        np.testing.assert_allclose(actual,target,atol=.001,rtol=0)
        print(name,'PASS',*[round(float(v),5) for v in actual])
if __name__=='__main__':
    check()
