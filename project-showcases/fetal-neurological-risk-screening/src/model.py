import tensorflow as tf
from tensorflow.keras import layers,Model
def build_model(input_shape=(224,224,3)):
    inputs=layers.Input(shape=input_shape); x=layers.Rescaling(1./255)(inputs)
    x=layers.Conv2D(32,3,activation="relu",padding="same")(x); x=layers.MaxPooling2D()(x)
    x=layers.Conv2D(64,3,activation="relu",padding="same")(x); x=layers.MaxPooling2D()(x)
    x=layers.Conv2D(128,3,activation="relu",padding="same",name="explain_conv")(x)
    x=layers.GlobalAveragePooling2D()(x); x=layers.Dropout(.3)(x); out=layers.Dense(1,activation="sigmoid")(x)
    model=Model(inputs,out); model.compile(optimizer="adam",loss="binary_crossentropy",metrics=["accuracy",tf.keras.metrics.AUC(name="auc")]); return model
