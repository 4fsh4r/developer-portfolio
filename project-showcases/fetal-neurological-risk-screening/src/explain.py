"""Grad-CAM utility for qualitative model debugging only."""
import tensorflow as tf
import matplotlib.pyplot as plt
def save_gradcam(model,image_path,output_path="artifacts/gradcam.png"):
    image=tf.keras.utils.load_img(image_path,target_size=(224,224)); x=tf.keras.utils.img_to_array(image)[None,...]
    layer=model.get_layer("explain_conv"); grad_model=tf.keras.Model(model.inputs,[layer.output,model.output])
    with tf.GradientTape() as tape:
        features,prediction=grad_model(x); target=prediction[:,0]
    grads=tape.gradient(target,features); weights=tf.reduce_mean(grads,axis=(1,2))
    heatmap=tf.reduce_sum(features*weights[:,None,None,:],axis=-1)[0]; heatmap=tf.maximum(heatmap,0)/(tf.reduce_max(heatmap)+1e-8)
    plt.figure(figsize=(5,5)); plt.imshow(image); plt.imshow(heatmap,cmap="jet",alpha=.35); plt.axis("off"); plt.tight_layout(); plt.savefig(output_path); plt.close()
    return output_path
