import numpy as np, pandas as pd
A=pd.read_pickle('data/derived/an.pkl'); A=A[A.in40]
rng=np.random.default_rng(0); B=500
def boot(df,stat):
    # day-block bootstrap: resample whole days
    g={d:x for d,x in df.groupby('day')}; days=list(g); vals=[]
    agg={d:(x.ae.sum(),x.pers_ae.sum(),x.err.sum(),x['cov'].sum(),len(x)) for d,x in g.items()}
    arr=np.array([agg[d] for d in days])
    for _ in range(B):
        s=arr[rng.integers(0,len(days),len(days))].sum(0); vals.append(stat(s))
    return np.percentile(vals,[2.5,97.5])
out=[]
for h in [1,3,6,12]:
    for m,df in A[A.h==h].groupby('month'):
        mae=df.ae.mean(); pm=df.pers_ae.mean(); skill=1-mae/pm
        lo,hi=boot(df,lambda s:s[0]/s[4]); slo,shi=boot(df,lambda s:1-s[0]/s[1])
        out.append(dict(h=h,month=m,n=len(df),mae=mae,mae_lo=lo,mae_hi=hi,persist_mae=pm,skill=skill,skill_lo=slo,skill_hi=shi,
            bias=df.err.mean(),coverage=df['cov'].mean(),width=df.width.mean(),abs_change=df.chg.abs().mean(),temp=df.act.mean()))
M=pd.DataFrame(out); M.to_csv('results/pattern_month.csv',index=False)
pd.set_option('display.width',250)
print(M.round(3).to_string(index=False))
