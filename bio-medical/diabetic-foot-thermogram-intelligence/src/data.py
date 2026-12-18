from pathlib import Path
import pandas as pd
import torch
from PIL import Image
from torch.utils.data import Dataset
from torchvision import transforms

class PlantarSegmentationDataset(Dataset):
    """CSV columns: image,mask. Paths may be absolute or relative to data_root."""
    def __init__(self, csv_file, data_root=".", image_size=256, augment=False):
        self.frame = pd.read_csv(csv_file)
        required = {"image", "mask"}
        if not required.issubset(self.frame.columns):
            raise ValueError(f"CSV must contain columns: {sorted(required)}")
        self.root = Path(data_root)
        self.size = image_size
        self.augment = augment
        self.image_transform = transforms.Compose([
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
        ])
        self.mask_transform = transforms.Compose([
            transforms.Resize((image_size, image_size), interpolation=transforms.InterpolationMode.NEAREST),
            transforms.PILToTensor(),
        ])
    def __len__(self): return len(self.frame)
    def _path(self, value):
        p = Path(str(value))
        return p if p.is_absolute() else self.root / p
    def __getitem__(self, index):
        row = self.frame.iloc[index]
        image = Image.open(self._path(row.image)).convert("RGB")
        mask = Image.open(self._path(row["mask"])).convert("L")
        if self.augment and torch.rand(()) < 0.5:
            image = transforms.functional.hflip(image)
            mask = transforms.functional.hflip(mask)
        x = self.image_transform(image)
        y = (self.mask_transform(mask).float() / 255.0 > 0.5).float()
        return x, y

class BilateralThermogramDataset(Dataset):
    """CSV columns: left_image,right_image,label; labels must be integer class IDs."""
    def __init__(self, csv_file, data_root=".", image_size=256):
        self.frame = pd.read_csv(csv_file)
        required = {"left_image", "right_image", "label"}
        if not required.issubset(self.frame.columns):
            raise ValueError(f"CSV must contain columns: {sorted(required)}")
        self.root = Path(data_root)
        self.transform = transforms.Compose([transforms.Resize((image_size,image_size)), transforms.ToTensor()])
    def __len__(self): return len(self.frame)
    def _load(self, value):
        p=Path(str(value)); p=p if p.is_absolute() else self.root/p
        return self.transform(Image.open(p).convert("RGB"))
    def __getitem__(self, index):
        row=self.frame.iloc[index]
        return self._load(row.left_image), self._load(row.right_image), torch.tensor(int(row.label),dtype=torch.long)
