import numpy as np, pandas as pd
meta=pd.read_pickle('data/raw/test_sequence_metadata.pkl')
x=np.load('data/raw/x_testing.npz')['x'][:,:,0]; y=np.load('data/raw/y_testing.npz')['y']
raw=np.load('data/derived/raw_predictions.npz'); means=raw['means']           # (4,P,N)
tab=pd.read_csv('data/derived/predictions_table_all60.csv')
N=len(meta); H=[1,3,6,12]
assert len(tab)==4*N
rows=[]
for k,h in enumerate(H):
    t=tab.iloc[k*N:(k+1)*N].reset_index(drop=True)
    assert (t.station.values==meta.stationID.values).all() and np.allclose(t.actual.values,y[:,k])
    d=pd.DataFrame({'station':t.station,'h':h,'pred':t.prediction,'act':t.actual,'lo':t.interval_low,'hi':t.interval_high,
        'last':x[:,-1],'x24':x[:,0],'end_utc':pd.to_datetime(meta.sequence_end_obsTimeUtc),'end_local':pd.to_datetime(meta.obsTimeLocal)})
    rows.append(d)
A=pd.concat(rows,ignore_index=True)
A['tgt_local']=A.end_local+pd.to_timedelta(A.h,unit='h')
A['month']=A.tgt_local.dt.to_period('M').astype(str); A['day']=A.tgt_local.dt.date.astype(str); A['hour']=A.tgt_local.dt.hour
A['err']=A.pred-A.act; A['ae']=A.err.abs()
A['pers_ae']=(A['last']-A.act).abs()            # persistence: temperature now = temperature later
A['chg']=A.act-A['last']                        # how much temperature actually changed over the horizon
A['cov']=(A.act>=A.lo)&(A.act<=A.hi); A['width']=A.hi-A.lo
top40=set(pd.read_csv('results/station_metrics_40.csv').station)
A['in40']=A.station.isin(top40)
A.to_parquet('an.parquet') if False else A.to_pickle('data/derived/an.pkl')
print(A.shape, A.month.value_counts().sort_index().to_dict(), A.end_local.min(), A.tgt_local.max())
print(A.groupby('h')[['ae','pers_ae']].mean().round(3))
