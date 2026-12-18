import argparse
import torch
from torch.utils.data import DataLoader
from torchmetrics.detection.mean_ap import MeanAveragePrecision
from .data import CXRDetectionDataset
from .models import build_detector

def collate(batch):return tuple(zip(*batch))
def main():
    p=argparse.ArgumentParser(description="Evaluate Faster R-CNN on an independent box-annotated CSV.")
    p.add_argument("--csv",required=True);p.add_argument("--data-root",default=".");p.add_argument("--checkpoint",default="artifacts/tb_detector.pt");args=p.parse_args()
    ds=CXRDetectionDataset(args.csv,args.data_root);loader=DataLoader(ds,batch_size=2,collate_fn=collate)
    device="cuda" if torch.cuda.is_available() else "cpu";payload=torch.load(args.checkpoint,map_location=device,weights_only=False)
    model=build_detector(payload["classes"]).to(device);model.load_state_dict(payload["model"]);model.eval();metric=MeanAveragePrecision(box_format="xyxy",iou_type="bbox")
    with torch.inference_mode():
        for images,targets in loader:
            preds=model([x.to(device) for x in images])
            preds=[{k:v.detach().cpu() for k,v in p.items()} for p in preds]
            targets=[{k:v.detach().cpu() for k,v in t.items()} for t in targets]
            metric.update(preds,targets)
    result=metric.compute()
    for key,value in result.items():print(key, value)
    print("Only interpret mAP from an independent patient/source-held-out set with validated annotation semantics.")
if __name__=="__main__":main()
