import argparse
from pathlib import Path
from src.data import load_dataset
from src.model import build_model
def main():
    p=argparse.ArgumentParser(); p.add_argument("--data",default="data"); p.add_argument("--epochs",type=int,default=5); p.add_argument("--output",default="artifacts/baseline.keras"); a=p.parse_args()
    train,val,classes=load_dataset(a.data); print("Class order:",classes)
    model=build_model(); model.summary(); model.fit(train,validation_data=val,epochs=a.epochs)
    Path(a.output).parent.mkdir(parents=True,exist_ok=True); model.save(a.output); print("Saved",a.output)
if __name__=="__main__": main()
