import argparse
from pathlib import Path
import torch
from torch.utils.data import DataLoader,random_split
from .data import CXRDetectionDataset
from .models import build_detector

def collate(batch):return tuple(zip(*batch))
def main():
    p=argparse.ArgumentParser();p.add_argument("--csv",required=True);p.add_argument("--data-root",default=".");p.add_argument("--out",default="artifacts/tb_detector.pt")
    p.add_argument("--classes",type=int,default=2,help="Foreground classes plus background class 0.");p.add_argument("--epochs",type=int,default=10);p.add_argument("--batch-size",type=int,default=2);args=p.parse_args()
    ds=CXRDetectionDataset(args.csv,args.data_root);nv=max(1,int(.2*len(ds)));nt=len(ds)-nv
    if nt<1:raise ValueError("Need at least two images with box annotations.")
    tr,_=random_split(ds,[nt,nv],generator=torch.Generator().manual_seed(42));loader=DataLoader(tr,batch_size=args.batch_size,shuffle=True,collate_fn=collate)
    device="cuda" if torch.cuda.is_available() else "cpu";model=build_detector(args.classes).to(device)
    opt=torch.optim.SGD([p for p in model.parameters() if p.requires_grad],lr=.002,momentum=.9,weight_decay=.0005)
    for epoch in range(args.epochs):
        model.train();losses=[]
        for images,targets in loader:
            images=[x.to(device) for x in images];targets=[{k:v.to(device) for k,v in t.items()} for t in targets]
            loss=sum(model(images,targets).values());opt.zero_grad();loss.backward();opt.step();losses.append(loss.item())
        Path(args.out).parent.mkdir(parents=True,exist_ok=True);torch.save({"model":model.state_dict(),"classes":args.classes,"epoch":epoch+1},args.out)
        print({"epoch":epoch+1,"train_loss":sum(losses)/max(1,len(losses))})
    print("Evaluate on a patient/source-held-out set with mAP and IoU before interpreting results.")
if __name__=="__main__":main()
