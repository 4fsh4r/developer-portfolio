import argparse, json
from pathlib import Path
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, Subset
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import classification_report, balanced_accuracy_score
from .data import BilateralThermogramDataset
from .models import BilateralConvNeXt

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--csv",required=True); p.add_argument("--data-root",default="."); p.add_argument("--out",default="artifacts/bilateral_convnext.pt")
    p.add_argument("--epochs",type=int,default=20); p.add_argument("--batch-size",type=int,default=8); p.add_argument("--classes",type=int,default=2)
    p.add_argument("--group-column",default="patient_id"); p.add_argument("--pretrained",action="store_true"); args=p.parse_args()
    frame=pd.read_csv(args.csv)
    if args.group_column not in frame.columns: raise ValueError(f"Patient-group column '{args.group_column}' is required to prevent image-level leakage.")
    splitter=GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42)
    tr,va=next(splitter.split(frame,frame.label,groups=frame[args.group_column]))
    ds=BilateralThermogramDataset(args.csv,args.data_root)
    train=DataLoader(Subset(ds,tr),batch_size=args.batch_size,shuffle=True); val=DataLoader(Subset(ds,va),batch_size=args.batch_size)
    device="cuda" if torch.cuda.is_available() else "cpu"; model=BilateralConvNeXt(args.classes,args.pretrained).to(device)
    opt=torch.optim.AdamW(model.parameters(),lr=1e-4,weight_decay=1e-4); loss_fn=nn.CrossEntropyLoss()
    best=0.; history=[]
    for epoch in range(args.epochs):
        model.train(); losses=[]
        for l,r,y in train:
            l,r,y=l.to(device),r.to(device),y.to(device); opt.zero_grad(); loss=loss_fn(model(l,r),y); loss.backward(); opt.step(); losses.append(loss.item())
        model.eval(); ys=[]; ps=[]
        with torch.no_grad():
            for l,r,y in val:
                pred=model(l.to(device),r.to(device)).argmax(1).cpu().tolist(); ps+=pred; ys+=y.tolist()
        score=balanced_accuracy_score(ys,ps); row={"epoch":epoch+1,"loss":sum(losses)/max(1,len(losses)),"val_balanced_accuracy":score}; history.append(row); print(row)
        if score>best:
            best=score; Path(args.out).parent.mkdir(parents=True,exist_ok=True)
            torch.save({"model":model.state_dict(),"classes":args.classes,"best_val_balanced_accuracy":best},args.out)
    Path(args.out).with_suffix(".history.json").write_text(json.dumps(history,indent=2))
    print(classification_report(ys,ps,zero_division=0))
    print("Research classification only; clinical interpretation is not supported.")
if __name__=="__main__": main()
