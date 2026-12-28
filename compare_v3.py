"""Compare separate implementations after independent computation."""
import json,sys
from pathlib import Path
import numpy as np
from verify_v3 import ROOT, SETS, require
sys.path.insert(0,str(ROOT/'paper1/scripts'))
import fx_analysis as v2
def compare():
    data=json.loads((ROOT/'research/results.json').read_text())
    for name,(start,n,_) in SETS.items():
        d=data[name]
        path=ROOT/'paper1'/(name+'.txt')
        g=v2.load_zeros(path,start,n)
        legacy=v2.fx_compute(g,range(2,120))
        errors=[abs(r['f']-legacy[r['x']]) for r in d['rows']]
        require(len(errors)==118 and max(errors)<(.01 if name=='zeros_ht' else .00001),name+' point mismatch')
        require(d['base']['counts']==[17,8,33] and d['extra']['counts']==[13,2,45],'sample counts')
        require(d['base']['positive'][:2]==[17,8],'base result')
        print(name,'118 points, max |V3 - V2| =',max(errors))
if __name__=='__main__':compare()
