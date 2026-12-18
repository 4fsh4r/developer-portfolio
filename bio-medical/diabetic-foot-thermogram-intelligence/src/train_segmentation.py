import argparse, json
from pathlib import Path
import torch
from torch import nn
from torch.utils.data import DataLoader, random_split
from .data import PlantarSegmentationDataset
from .models import UNet

def dice_score(logits, target, eps=1e-6):
    pred=(torch.sigmoid(logits)>0.5).float()
    dims=(1,2,3)
    return ((2*(pred*target).sum(dims)+eps)/(pred.sum(dims)+target.sum(dims)+eps)).mean().item()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--csv",required=True); p.add_argument("--data-root",default="."); p.add_argument("--out",default="artifacts/foot_unet.pt")
    p.add_argument("--epochs",type=int,default=30); p.add_argument("--batch-size",type=int,default=8); p.add_argument("--size",type=int,default=256)
    p.add_argument("--val-fraction",type=float,default=.2); args=p.parse_args()
    device="cuda" if torch.cuda.is_available() else "cpu"
    ds=PlantarSegmentationDataset(args.csv,args.data_root,args.size,augment=True)
    n_val=max(1,int(len(ds)*args.val_fraction)); n_train=len(ds)-n_val
    if n_train<1: raise ValueError("Dataset needs at least two samples.")
    train_ds,val_ds=random_split(ds,[n_train,n_val],generator=torch.Generator().manual_seed(42))
    # Disable augmentation in validation by using a second non-augmented dataset with same indices.
    val_base=PlantarSegmentationDataset(args.csv,args.data_root,args.size,augment=False)
    val_ds.dataset=val_base
    train=DataLoader(train_ds,batch_size=args.batch_size,shuffle=True)
    val=DataLoader(val_ds,batch_size=args.batch_size)
    model=UNet().to(device); opt=torch.optim.AdamW(model.parameters(),lr=2e-4,weight_decay=1e-4)
    bce=nn.BCEWithLogitsLoss()
    best=0.0; history=[]
    for epoch in range(args.epochs):
        model.train(); losses=[]
        for x,y in train:
            x,y=x.to(device),y.to(device); opt.zero_grad(); logits=model(x)
            prob=torch.sigmoid(logits); intersection=(prob*y).sum((1,2,3))
            dice_loss=1-(2*intersection+1)/(prob.sum((1,2,3))+y.sum((1,2,3))+1)
            loss=bce(logits,y)+dice_loss.mean(); loss.backward(); opt.step(); losses.append(loss.item())
        model.eval(); scores=[]
        with torch.no_grad():
            for x,y in val: scores.append(dice_score(model(x.to(device)),y.to(device)))
        score=sum(scores)/max(1,len(scores)); row={"epoch":epoch+1,"train_loss":sum(losses)/max(1,len(losses)),"val_dice":score}; history.append(row); print(row)
        if score>best:
            best=score; Path(args.out).parent.mkdir(parents=True,exist_ok=True)
            torch.save({"model":model.state_dict(),"image_size":args.size,"best_val_dice":best},args.out)
    Path(args.out).with_suffix(".history.json").write_text(json.dumps(history,indent=2))
    print(f"Best validation Dice: {best:.4f}; checkpoint: {args.out}")
if __name__=="__main__": main()
