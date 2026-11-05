import os; os.environ["TF_CPP_MIN_LOG_LEVEL"]="3"
import numpy as np, tf_keras, tensorflow as tf, time
def nll(y_true, y_pred): return -y_pred.log_prob(y_true)
bnn = tf_keras.models.load_model('model', custom_objects={'nll': nll})
x=np.load('x_testing.npz')['x'][:2000].astype('float32')
t=time.time(); p=bnn(tf.convert_to_tensor(x),training=False); print(time.time()-t)
print([type(q).__name__ for q in p], p[0].mean().shape)
a=p[0].mean().numpy()[:5,0]; b=bnn(tf.convert_to_tensor(x),training=False)[0].mean().numpy()[:5,0]
print(a,b)  # differ => weight sampling is active
