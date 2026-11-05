import numpy as np, tensorflow as tf, time
from bnn import load
m = load()
x=np.load('data/raw/x_testing.npz')['x'].astype('float32'); y=np.load('data/raw/y_testing.npz')['y']
rng=np.random.default_rng(0); idx=np.sort(rng.choice(len(x),20000,replace=False))
xs=tf.convert_to_tensor(x[idx]); t=time.time()
means=[[] for _ in range(4)]
for i in range(10):
    p=m(xs,training=False)
    for k in range(4): means[k].append(p[k].mean().numpy()[:,0])
print("time/10 passes", time.time()-t)
print("pass-to-pass diff (should be >0 if weights sampled):", np.abs(means[0][0]-means[0][1]).mean())
for k,h in enumerate((1,3,6,12)):
    print(h,"h MAE", np.abs(np.mean(means[k],0)-y[idx,k]).mean().round(3))
print("notebook full-test MAE: 0.621 1.444 2.408 3.656")
