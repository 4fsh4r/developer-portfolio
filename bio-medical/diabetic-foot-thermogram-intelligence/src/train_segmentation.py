import argparse,json
from pathlib import Path
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader,Subset
from sklearn.model_selection import GroupShuffleSplit
from .data import PlantarSegmentationDataset
from .models import UNet

def dice_score(logits,target,eps=1e-6):
    pred=(torch.sigmoid(logits)>0.5).float();dims=(1,2,3)
    return ((2*(pred*target).sum(dims)+eps)/(pred.sum(dims)+target.sum(dims)+eps)).mean().item()

def main():
    p=argparse.ArgumentParser();p.add_argument("--csv",required=True);p.add_argument("--data-root",default=".");p.add_argument("--out",default="artifacts/foot_unet.pt")
    p.add_argument("--epochs",type=int,default=30);p.add_argument("--batch-size",type=int,default=8);p.add_argument("--size",type=int,default=256);p.add_argument("--group-column",default="patient_id");args=p.parse_args()
    frame=pd.read_csv(args.csv)
    if args.group_column not in frame:raise ValueError(f"{args.group_column} column is required for patient-grouped split.")
    tr,va=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(frame,groups=frame[args.group_column]))
    ds_aug=PlantarSegmentationDataset(args.csv,args.data_root,args.size,augment=True);ds_plain=PlantarSegmentationDataset(args.csv,args.data_root,args.size,augment=False)
    train=DataLoader(Subset(ds_aug,tr),batch_size=args.batch_size,shuffle=True);val=DataLoader(Subset(ds_plain,va),batch_size=args.batch_size)
    device="cuda" if torch.cuda.is_available() else "cpu";model=UNet().to(device);opt=torch.optim.AdamW(model.parameters(),lr=2e-4,weight_decay=1e-4);bce=nn.BCEWithLogitsLoss()
    best=0.;history=[]
    for epoch in range(args.epochs):
        model.train();losses=[]
        for x,y in train:
            x,y=x.to(device),y.to(device);opt.zero_grad();logits=model(x);prob=torch.sigmoid(logits)
            inter=(prob*y).sum((1,2,3));dl=1-(2*inter+1)/(prob.sum((1,2,3))+y.sum((1,2,3))+1)
            loss=bce(logits,y)+dl.mean();loss.backward();opt.step();losses.append(loss.item())
        model.eval();scores=[]
        with torch.no_grad():
            for x,y in val:scores.append(dice_score(model(x.to(device)),y.to(device)))
        score=sum(scores)/max(1,len(scores));row={"epoch":epoch+1,"train_loss":sum(losses)/max(1,len(losses)),"val_dice":score};history.append(row);print(row)
        if score>best:
            best=score;Path(args.out).parent.mkdir(parents=True,exist_ok=True);torch.save({"model":model.state_dict(),"image_size":args.size,"best_val_dice":best},args.out)
    Path(args.out).with_suffix(".history.json").write_text(json.dumps(history,indent=2))
    print(f"Best validation Dice: {best:.4f}; checkpoint: {args.out}")
if __name__=="__main__":main()
