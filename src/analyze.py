import numpy as np, pandas as pd, json
rng = np.random.default_rng(7)
tab = pd.read_csv('data/derived/predictions_table_all60.csv', parse_dates=['timestamp'])
tab['abs_error'] = (tab.prediction - tab.actual).abs()
tab['width'] = tab.interval_high - tab.interval_low
tab['covered'] = (tab.actual >= tab.interval_low) & (tab.actual <= tab.interval_high)
local = tab.timestamp.dt.tz_localize('UTC').dt.tz_convert('America/New_York')
tab['month'] = local.dt.strftime('%Y-%m'); tab['day'] = local.dt.strftime('%Y-%m-%d')

# station set: the 40 test stations with most 1-h sequences (no list given yet)
n1 = tab[tab.horizon==1].groupby('station').size().sort_values(ascending=False)
keep = list(n1.index[:40]); print("kept 40; smallest n =", n1.iloc[39], "| dropped:", dict(n1.iloc[40:]))
T = tab[tab.station.isin(keep) & tab.month.between('2026-01','2026-07')].copy()
T.to_csv('results/predictions_table_40.csv.gz', index=False)

# --- Metric 1: average error per station (and per month)
m1 = T.groupby(['station','horizon']).agg(n=('abs_error','size'), mae=('abs_error','mean'),
        rmse=('abs_error', lambda s: np.sqrt((s**2).mean())), coverage=('covered','mean'), width=('width','mean')).reset_index()
m1m = T.groupby(['station','month','horizon']).agg(n=('abs_error','size'), mae=('abs_error','mean'),
        width=('width','mean'), coverage=('covered','mean')).reset_index()

# --- Metric 2/3: 95% interval width per station, with day-block bootstrap CI (hours within a day are correlated)
def block_ci(g, col, B=1000):
    d = g.groupby('day')[col].agg(['sum','count']); s=d['sum'].values; c=d['count'].values
    idx = rng.integers(0,len(d),(B,len(d)))
    bs = s[idx].sum(1)/c[idx].sum(1)
    return np.percentile(bs,[2.5,97.5])
rows=[]
for (st,h),g in T.groupby(['station','horizon']):
    lo,hi = block_ci(g,'width'); elo,ehi = block_ci(g,'abs_error')
    rows.append(dict(station=st,horizon=h,width_lo=lo,width_hi=hi,mae_lo=elo,mae_hi=ehi))
m1 = m1.merge(pd.DataFrame(rows), on=['station','horizon'])

# how width varies across stations: spread of station-mean widths + bootstrap CI over stations
spread=[]
for h,g in m1.groupby('horizon'):
    w=g.width.values; sd=w.std(ddof=1); cv=sd/w.mean()
    bs=[ (lambda x:(x.std(ddof=1)/x.mean()))(rng.choice(w,len(w))) for _ in range(5000)]
    bsd=[ rng.choice(w,len(w)).std(ddof=1) for _ in range(5000)]
    mlo,mhi = np.percentile([rng.choice(w,len(w)).mean() for _ in range(5000)],[2.5,97.5])
    spread.append(dict(horizon=h, mean_width=w.mean(), mean_ci_lo=mlo, mean_ci_hi=mhi, sd_across_stations=sd,
        sd_ci_lo=np.percentile(bsd,2.5), sd_ci_hi=np.percentile(bsd,97.5), cv=cv, cv_ci_lo=np.percentile(bs,2.5), cv_ci_hi=np.percentile(bs,97.5),
        min_width=w.min(), max_width=w.max()))
spread=pd.DataFrame(spread)

# --- Station info + simple urban proxies
st = pd.read_csv('data/raw/Stations-Locations.csv'); st['Station ID']=st['Station ID'].str.strip()
st = st.drop_duplicates('Station ID', keep='last')
st['station'] = 'BSEC-' + st['Station ID']
dl,dn = 39.2904,-76.6122   # Inner Harbor
st['km_from_downtown'] = np.sqrt(((st.Latitude-dl)*111)**2 + ((st.Longitude-dn)*111*np.cos(np.radians(dl)))**2)
info = st[['station','Site Name','Site Type','Latitude','Longitude','km_from_downtown']]
m1 = m1.merge(info, on='station', how='left')
m1.to_csv('results/station_metrics_40.csv', index=False); m1m.to_csv('results/station_month_metrics_40.csv', index=False)
spread.to_csv('results/width_spread.csv', index=False)

print(spread.round(3).to_string())
for h in (1,12):
    g=m1[m1.horizon==h].sort_values('mae')
    print(f"\n{h}h best 5:\n", g[['station','Site Name','Site Type','km_from_downtown','mae','width','coverage','n']].head(5).round(3).to_string(index=False))
    print(f"{h}h worst 5:\n", g[['station','Site Name','Site Type','km_from_downtown','mae','width','coverage','n']].tail(5).round(3).to_string(index=False))
from scipy.stats import spearmanr
for h in (1,3,6,12):
    g=m1[m1.horizon==h].dropna(subset=['km_from_downtown'])
    r1=spearmanr(g.km_from_downtown,g.mae); r2=spearmanr(g.km_from_downtown,g.width)
    print(h,"h Spearman dist-downtown vs MAE r=%.2f p=%.3f | vs width r=%.2f p=%.3f"%(r1[0],r1[1],r2[0],r2[1]))
print(m1[m1.horizon==1].groupby('Site Type').agg(n=('mae','size'),mae=('mae','mean'),width=('width','mean')).round(3))
print(m1.groupby('horizon')[['mae','width','coverage']].mean().round(3))
print(m1m.groupby(['month','horizon']).mae.mean().unstack().round(2))
