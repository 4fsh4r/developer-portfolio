import argparse
import pandas as pd
import torch
from torch.utils.data import DataLoader
from sklearn.metrics import classification_report,balanced_accuracy_score,confusion_matrix
from .data import BilateralThermogramDataset
from .models import BilateralConvNeXt

def main():
    p=argparse.ArgumentParser(description="Evaluate a bilateral model on a locked patient-held-out CSV.")
    p.add_argument("--csv",required=True);p.add_argument("--data-root",default=".");p.add_argument("--checkpoint",default="artifacts/bilateral_convnext.pt");p.add_argument("--batch-size",type=int,default=8);args=p.parse_args()
    frame=pd.read_csv(args.csv)
    if "patient_id" not in frame:raise ValueError("Test CSV must include patient_id for provenance auditing.")
    if frame.patient_id.duplicated().any():print("Note: multiple visits/images per patient are present; metrics below are image-level unless aggregated by patient.")
    ds=BilateralThermogramDataset(args.csv,args.data_root);loader=DataLoader(ds,batch_size=args.batch_size)
    device="cuda" if torch.cuda.is_available() else "cpu";payload=torch.load(args.checkpoint,map_location=device,weights_only=False)
    model=BilateralConvNeXt(payload["classes"]);model.load_state_dict(payload["model"]);model.to(device).eval()
    y_true=[];y_pred=[]
    with torch.inference_mode():
        for l,r,y in loader:y_true+=y.tolist();y_pred+=model(l.to(device),r.to(device)).argmax(1).cpu().tolist()
    print("Balanced accuracy:",balanced_accuracy_score(y_true,y_pred));print("Confusion matrix:\n",confusion_matrix(y_true,y_pred));print(classification_report(y_true,y_pred,zero_division=0))
    print("Only report results from a genuinely held-out patient cohort; do not use validation data as test data.")
if __name__=="__main__":main()
