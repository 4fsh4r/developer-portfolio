"""Load image folders: data/<class_name>/*.png|jpg."""
from pathlib import Path
import tensorflow as tf
IMAGE_SIZE=(224,224)
def load_dataset(directory="data",batch_size=16,validation_split=.2):
    root=Path(directory)
    if not root.exists(): raise FileNotFoundError(f"Dataset folder not found: {root}")
    train=tf.keras.utils.image_dataset_from_directory(root,validation_split=validation_split,subset="training",seed=42,image_size=IMAGE_SIZE,batch_size=batch_size,label_mode="binary")
    val=tf.keras.utils.image_dataset_from_directory(root,validation_split=validation_split,subset="validation",seed=42,image_size=IMAGE_SIZE,batch_size=batch_size,label_mode="binary")
    return train.prefetch(tf.data.AUTOTUNE),val.prefetch(tf.data.AUTOTUNE),train.class_names
