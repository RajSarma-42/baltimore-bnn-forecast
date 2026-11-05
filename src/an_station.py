import numpy as np, pandas as pd
from scipy.stats import spearmanr
A=pd.read_pickle('data/derived/an.pkl'); A=A[A.in40]
locs=pd.read_csv('results/station_metrics_40.csv')[['station','Site Name','Site Type','km_from_downtown']].drop_duplicates('station')
res=[]
for h in [1,3,6,12]:
    b=A[A.h==h]
    P=b.pivot_table(index='station',columns='month',values='ae',aggfunc='mean')
    R=P.rank(axis=0,ascending=False)   # 1 = worst
    # Kendall's W across months
    m,n=R.shape[1],R.shape[0]; S=((R.sum(1)-R.sum(1).mean())**2).sum(); W=12*S/(m**2*(n**3-n))
    rhos=[spearmanr(P.iloc[:,i],P.iloc[:,j])[0] for i in range(m) for j in range(i+1,m)]
    worst10=(R<=10).sum(1)
    res.append(pd.DataFrame({'h':h,'station':P.index,'mean_rank':R.mean(1).values,'months_in_worst10':worst10.values,'months_in_best10':(R>n-10).sum(1).values,'mae':b.groupby('station').ae.mean().reindex(P.index).values,
        'skill':(1-b.groupby('station').ae.mean()/b.groupby('station').pers_ae.mean()).reindex(P.index).values}))
    print(f'h={h}: Kendall W={W:.2f}, mean month-to-month Spearman={np.mean(rhos):.2f} (min {np.min(rhos):.2f})')
S=pd.concat(res).merge(locs,on='station',how='left')
S.to_csv('results/pattern_station.csv',index=False)
# consistently worst across all horizons
agg=S.groupby('station').agg(worst10=('months_in_worst10','sum'),best10=('months_in_best10','sum'),mean_rank=('mean_rank','mean')).merge(locs,on='station')
agg=agg.sort_values('worst10',ascending=False)
pd.set_option('display.width',220)
print('out of 24 month-horizon slots:'); print(agg.head(10).round(1).to_string(index=False)); print(agg.tail(6).round(1).to_string(index=False))
# cold exposure per station vs MAE (h=1)
b=A[A.h==1]; ce=b.groupby('station').apply(lambda d:(d['last']<-7).mean()); mae=b.groupby('station').ae.mean()
mae_nocold=b[b['last']>=-7].groupby('station').ae.mean()
print('corr(cold share, 1h MAE)=',spearmanr(ce,mae)[0].round(2),' corr(km, 1h MAE)=',spearmanr(locs.set_index('station').km_from_downtown.reindex(mae.index),mae,nan_policy='omit')[0].round(2),
      ' corr(km, 1h MAE excl. <-7C)=',spearmanr(locs.set_index('station').km_from_downtown.reindex(mae.index),mae_nocold,nan_policy='omit')[0].round(2))
print(pd.DataFrame({'cold_share':ce,'mae':mae,'mae_excl_cold':mae_nocold}).sort_values('mae',ascending=False).head(8).round(3))
