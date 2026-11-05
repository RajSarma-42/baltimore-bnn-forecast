import numpy as np, pandas as pd, tensorflow as tf, os, time
from bnn import load
m = load()
x = np.load('data/raw/x_testing.npz')['x'].astype('float32')
y = np.load('data/raw/y_testing.npz')['y']
meta = pd.read_pickle('data/raw/test_sequence_metadata.pkl')
assert len(x)==len(y)==len(meta)
N=len(x); P=100; H=(1,3,6,12)
means=np.zeros((4,P,N),np.float32); vars_=np.zeros((4,P,N),np.float32)
t=time.time()
for c0 in range(0,N,20000):
    xs=tf.convert_to_tensor(x[c0:c0+20000])
    for i in range(P):
        p=m(xs,training=False)
        for k in range(4):
            means[k,i,c0:c0+20000]=p[k].mean().numpy()[:,0]
            vars_[k,i,c0:c0+20000]=p[k].variance().numpy()[:,0]
    print(f"chunk {c0}/{N} done {time.time()-t:.0f}s", flush=True)
np.savez('data/derived/raw_predictions.npz', means=means, vars=vars_)

rng=np.random.default_rng(42)
pred=np.zeros((4,N)); lo=np.zeros((4,N)); hi=np.zeros((4,N)); vtot=np.zeros((4,N))
for k in range(4):
    pred[k]=means[k].mean(0)
    vtot[k]=vars_[k].mean(0)+means[k].var(0)          # same as notebook get_var_total
    for c0 in range(0,N,10000):                        # same recipe as notebook: 10 draws per pass, 2.5/97.5 pct
        mu=means[k,:,c0:c0+10000]; sd=np.sqrt(vars_[k,:,c0:c0+10000])
        d=rng.normal(mu[:,None,:], sd[:,None,:], size=(P,10,mu.shape[1])).reshape(P*10,-1)
        lo[k,c0:c0+10000]=np.percentile(d,2.5,axis=0); hi[k,c0:c0+10000]=np.percentile(d,97.5,axis=0)
    print("intervals done",H[k],flush=True)
end=pd.to_datetime(meta['sequence_end_obsTimeUtc'])
parts=[]
for k,h in enumerate(H):
    parts.append(pd.DataFrame({'station':meta['stationID'].values,
        'timestamp':(end+pd.Timedelta(hours=h)).values,'horizon':h,
        'prediction':pred[k],'actual':y[:,k],'interval_low':lo[k],'interval_high':hi[k],'pred_var':vtot[k]}))
tab=pd.concat(parts,ignore_index=True)
tab.to_parquet('predictions_table_all60.parquet') if False else None
tab.to_csv('data/derived/predictions_table_all60.csv',index=False)
print("saved", tab.shape)
for h in H:
    s=tab[tab.horizon==h]; print(h,"MAE",(s.prediction-s.actual).abs().mean().round(3),"coverage",((s.actual>=s.interval_low)&(s.actual<=s.interval_high)).mean().round(4))
