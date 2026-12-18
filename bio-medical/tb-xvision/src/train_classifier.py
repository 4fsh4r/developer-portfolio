import argparse,json
from pathlib import Path
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader,Subset
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import classification_report,balanced_accuracy_score
from .data import CXRClassificationDataset
from .models import CXRClassifier

def main():
    p=argparse.ArgumentParser();p.add_argument("--csv",required=True);p.add_argument("--data-root",default=".");p.add_argument("--out",default="artifacts/tb_classifier.pt")
    p.add_argument("--classes",type=int,default=5);p.add_argument("--epochs",type=int,default=15);p.add_argument("--batch-size",type=int,default=8)
    p.add_argument("--backbone",choices=["densenet121","convnext_tiny"],default="densenet121");p.add_argument("--pretrained",action="store_true");args=p.parse_args()
    df=pd.read_csv(args.csv)
    if "patient_id" not in df:raise ValueError("patient_id is mandatory for patient-grouped splitting.")
    tr,va=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(df,df.label,groups=df.patient_id))
    ds=CXRClassificationDataset(args.csv,args.data_root);train=DataLoader(Subset(ds,tr),batch_size=args.batch_size,shuffle=True);val=DataLoader(Subset(ds,va),batch_size=args.batch_size)
    device="cuda" if torch.cuda.is_available() else "cpu";model=CXRClassifier(args.classes,args.backbone,args.pretrained).to(device)
    opt=torch.optim.AdamW(model.parameters(),lr=1e-4,weight_decay=1e-4);criterion=nn.CrossEntropyLoss();best=0.;history=[]
    for epoch in range(args.epochs):
        model.train();losses=[]
        for x,y in train:
            x,y=x.to(device),y.to(device);opt.zero_grad();loss=criterion(model(x),y);loss.backward();opt.step();losses.append(loss.item())
        model.eval();ys=[];ps=[]
        with torch.no_grad():
            for x,y in val:ps+=model(x.to(device)).argmax(1).cpu().tolist();ys+=y.tolist()
        score=balanced_accuracy_score(ys,ps);row={"epoch":epoch+1,"loss":sum(losses)/max(1,len(losses)),"val_balanced_accuracy":score};history.append(row);print(row)
        if score>best:
            best=score;Path(args.out).parent.mkdir(parents=True,exist_ok=True);torch.save({"model":model.state_dict(),"classes":args.classes,"backbone":args.backbone,"best_val_balanced_accuracy":best},args.out)
    Path(args.out).with_suffix(".history.json").write_text(json.dumps(history,indent=2))
    print(classification_report(ys,ps,zero_division=0));print("Research result only; review label semantics and externally validate.")
if __name__=="__main__":main()
