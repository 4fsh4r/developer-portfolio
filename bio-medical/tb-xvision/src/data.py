from pathlib import Path
import pandas as pd
import torch
from PIL import Image
from torch.utils.data import Dataset
from torchvision import transforms

class CXRClassificationDataset(Dataset):
    """CSV columns: image,label,patient_id. Patient IDs are required for grouped splits."""
    def __init__(self,csv_file,data_root=".",image_size=384):
        self.frame=pd.read_csv(csv_file);self.root=Path(data_root)
        if not {"image","label"}.issubset(self.frame.columns):raise ValueError("CSV requires image,label")
        self.tf=transforms.Compose([transforms.Resize((image_size,image_size)),transforms.Grayscale(3),transforms.ToTensor(),transforms.Normalize([.485]*3,[.229]*3)])
    def __len__(self):return len(self.frame)
    def __getitem__(self,i):
        row=self.frame.iloc[i];p=Path(str(row.image));p=p if p.is_absolute() else self.root/p
        return self.tf(Image.open(p).convert("L")),torch.tensor(int(row.label),dtype=torch.long)

class CXRDetectionDataset(Dataset):
    """CSV columns: image,xmin,ymin,xmax,ymax,label; coordinates refer to original image pixels."""
    def __init__(self,csv_file,data_root=".",image_size=512):
        self.frame=pd.read_csv(csv_file);self.root=Path(data_root);self.size=image_size
        required={"image","xmin","ymin","xmax","ymax","label"}
        if not required.issubset(self.frame.columns):raise ValueError(f"CSV requires {sorted(required)}")
        self.images=list(self.frame.image.unique())
    def __len__(self):return len(self.images)
    def __getitem__(self,i):
        name=self.images[i];p=Path(str(name));p=p if p.is_absolute() else self.root/p
        image=Image.open(p).convert("RGB");w,h=image.size
        rows=self.frame[self.frame.image==name]
        boxes=rows[["xmin","ymin","xmax","ymax"]].to_numpy(dtype="float32")
        boxes[:,[0,2]]*=self.size/w;boxes[:,[1,3]]*=self.size/h
        boxes[:,[0,2]]=boxes[:,[0,2]].clip(0,self.size);boxes[:,[1,3]]=boxes[:,[1,3]].clip(0,self.size)
        valid=(boxes[:,2]>boxes[:,0])&(boxes[:,3]>boxes[:,1]);boxes=boxes[valid]
        labels=rows.label.to_numpy(dtype="int64")[valid]
        from torchvision.transforms.functional import resize,to_tensor
        image=resize(image,[self.size,self.size])
        return to_tensor(image),{"boxes":torch.as_tensor(boxes,dtype=torch.float32),"labels":torch.as_tensor(labels,dtype=torch.int64)}
