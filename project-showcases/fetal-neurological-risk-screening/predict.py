import argparse,json
import numpy as np
import tensorflow as tf
from PIL import Image
def main():
    p=argparse.ArgumentParser(); p.add_argument("--model",default="artifacts/baseline.keras"); p.add_argument("--image",required=True); p.add_argument("--threshold",type=float,default=.5); a=p.parse_args()
    model=tf.keras.models.load_model(a.model); image=Image.open(a.image).convert("RGB").resize((224,224))
    score=float(model.predict(np.asarray(image,dtype="float32")[None,...],verbose=0)[0][0])
    print(json.dumps({"class_1_score":round(score,5),"threshold":a.threshold,"predicted_training_label":int(score>=a.threshold),"warning":"Experimental output only; not a medical finding or diagnosis."},indent=2))
if __name__=="__main__": main()
