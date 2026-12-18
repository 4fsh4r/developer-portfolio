import argparse
import pandas as pd
import torch
from torch.utils.data import DataLoader
from sklearn.metrics import classification_report,balanced_accuracy_score,confusion_matrix,roc_auc_score
from .data import CXRClassificationDataset
from .models import CXRClassifier

def main():
    p=argparse.ArgumentParser(description="Evaluate a classifier on a locked patient/source-held-out CSV.")
    p.add_argument("--csv",required=True);p.add_argument("--data-root",default=".");p.add_argument("--checkpoint",default="artifacts/tb_classifier.pt");p.add_argument("--batch-size",type=int,default=8);args=p.parse_args()
    frame=pd.read_csv(args.csv)
    if "patient_id" not in frame:raise ValueError("Test CSV must include patient_id.")
    ds=CXRClassificationDataset(args.csv,args.data_root);loader=DataLoader(ds,batch_size=args.batch_size)
    device="cuda" if torch.cuda.is_available() else "cpu";payload=torch.load(args.checkpoint,map_location=device,weights_only=False)
    model=CXRClassifier(payload["classes"],payload["backbone"]);model.load_state_dict(payload["model"]);model.to(device).eval()
    y_true=[];y_pred=[];probs=[]
    with torch.inference_mode():
        for x,y in loader:
            logits=model(x.to(device));probs.extend(torch.softmax(logits,1).cpu().tolist());y_pred+=logits.argmax(1).cpu().tolist();y_true+=y.tolist()
    print("Balanced accuracy:",balanced_accuracy_score(y_true,y_pred));print("Confusion matrix:\n",confusion_matrix(y_true,y_pred));print(classification_report(y_true,y_pred,zero_division=0))
    try:print("Macro AUROC:",roc_auc_score(y_true,probs,multi_class="ovr",average="macro"))
    except ValueError as exc:print("AUROC unavailable for this test label distribution:",exc)
    print("Use a locked, independent patient/source-held-out set. This is not a clinical validation result.")
if __name__=="__main__":main()
