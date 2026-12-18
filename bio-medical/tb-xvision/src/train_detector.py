import argparse
from pathlib import Path
import pandas as pd
import torch
from torch.utils.data import DataLoader,Subset
from sklearn.model_selection import GroupShuffleSplit
from .data import CXRDetectionDataset
from .models import build_detector

def collate(batch):return tuple(zip(*batch))
def main():
    p=argparse.ArgumentParser();p.add_argument("--csv",required=True);p.add_argument("--data-root",default=".");p.add_argument("--out",default="artifacts/tb_detector.pt")
    p.add_argument("--classes",type=int,default=2,help="Foreground classes plus background class 0.");p.add_argument("--epochs",type=int,default=10);p.add_argument("--batch-size",type=int,default=2);p.add_argument("--group-column",default="patient_id");args=p.parse_args()
    frame=pd.read_csv(args.csv)
    if args.group_column not in frame:raise ValueError(f"{args.group_column} is required to group images by patient.")
    image_frame=frame[["image",args.group_column]].drop_duplicates("image").reset_index(drop=True)
    tr,va=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(image_frame,groups=image_frame[args.group_column]))
    train_names=set(image_frame.iloc[tr].image);train_rows=frame[frame.image.isin(train_names)].copy()
    # Dataset uses a temporary CSV to ensure no validation image enters the training set.
    temp=Path(args.out).with_suffix(".train_manifest.csv");temp.parent.mkdir(parents=True,exist_ok=True);train_rows.to_csv(temp,index=False)
    ds=CXRDetectionDataset(temp,args.data_root);loader=DataLoader(ds,batch_size=args.batch_size,shuffle=True,collate_fn=collate)
    device="cuda" if torch.cuda.is_available() else "cpu";model=build_detector(args.classes).to(device)
    opt=torch.optim.SGD([p for p in model.parameters() if p.requires_grad],lr=.002,momentum=.9,weight_decay=.0005)
    for epoch in range(args.epochs):
        model.train();losses=[]
        for images,targets in loader:
            images=[x.to(device) for x in images];targets=[{k:v.to(device) for k,v in t.items()} for t in targets]
            loss=sum(model(images,targets).values());opt.zero_grad();loss.backward();opt.step();losses.append(loss.item())
        torch.save({"model":model.state_dict(),"classes":args.classes,"epoch":epoch+1},args.out)
        print({"epoch":epoch+1,"train_loss":sum(losses)/max(1,len(losses))})
    temp.unlink(missing_ok=True)
    print(f"Training used {len(tr)} patient-grouped images. Validation images ({len(va)}) were held out; run a separate detector evaluation before use.")
if __name__=="__main__":main()
