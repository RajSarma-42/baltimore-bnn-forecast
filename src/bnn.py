import os; os.environ["TF_CPP_MIN_LOG_LEVEL"]="3"
import numpy as np, tf_keras, tensorflow as tf, tensorflow_probability as tfp
from tf_keras import layers
tfd = tfp.distributions

def posterior(kernel_size, bias_size=0, dtype=None):
    n = kernel_size + bias_size
    num_components = n + n * (n + 1) // 2
    return tf_keras.Sequential([
        tfp.layers.VariableLayer(num_components, dtype=dtype),
        tfp.layers.DistributionLambda(lambda t: tfd.MultivariateNormalTriL(
            loc=t[..., :n], scale_tril=tfp.bijectors.FillScaleTriL()(t[..., n:])))])

def prior(kernel_size, bias_size=0, dtype=None):
    n = kernel_size + bias_size
    return tf_keras.Sequential([tfp.layers.DistributionLambda(lambda _: tfd.MultivariateNormalTriL(
        loc=tf.zeros(n, dtype=dtype), scale_tril=tf.eye(n, dtype=dtype) * 0.25))])

def build(kl_weight=1/458221):
    tf_keras.backend.clear_session()
    inputs = layers.Input(shape=(24, 1), name="weather_input")
    x = layers.LSTM(64, return_sequences=True, name="lstm_shared_1")(inputs)
    x = layers.LSTM(32, return_sequences=False, name="lstm_shared_2")(x)
    dv = tfp.layers.DenseVariational(units=8, make_prior_fn=prior, make_posterior_fn=posterior,
                                     kl_weight=kl_weight, activation='sigmoid')(x)
    outs = []
    for h in (1,3,6,12):
        outs.append(tfp.layers.IndependentNormal(1, name=f"pred_{h}h")(layers.Dense(units=2)(dv)))
    return tf_keras.Model(inputs=inputs, outputs=outs)

def load():
    m = build()
    m.load_weights('model/variables/variables').expect_partial()
    return m
