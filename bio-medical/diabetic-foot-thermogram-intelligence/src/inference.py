from pathlib import Path
import torch
from torchvision import transforms
from .models import UNet

def load_segmentation_model(checkpoint="artifacts/foot_unet.pt",device=None):
    device=device or ("cuda" if torch.cuda.is_available() else "cpu")
    payload=torch.load(checkpoint,map_location=device,weights_only=False)
    model=UNet().to(device);model.load_state_dict(payload["model"]);model.eval()
    size=int(payload.get("image_size",256))
    return model,device,size

@torch.inference_mode()
def segment_palm(image,checkpoint="artifacts/foot_unet.pt"):
    """Returns a model mask only when a trained checkpoint is supplied."""
    model,device,size=load_segmentation_model(checkpoint)
    x=transforms.Compose([transforms.Resize((size,size)),transforms.ToTensor()])(image.convert("RGB")).unsqueeze(0).to(device)
    return torch.sigmoid(model(x))[0,0].cpu().numpy()

def classify_pair(left_image,right_image,checkpoint="artifacts/bilateral_convnext.pt"):
    """Returns numeric research class scores for a paired left/right thermogram."""
    from .models import BilateralConvNeXt
    payload=torch.load(checkpoint,map_location="cpu",weights_only=False)
    model=BilateralConvNeXt(payload["classes"],pretrained=False)
    model.load_state_dict(payload["model"]);model.eval()
    size=256
    tf=transforms.Compose([transforms.Resize((size,size)),transforms.ToTensor()])
    left=tf(left_image.convert("RGB")).unsqueeze(0);right=tf(right_image.convert("RGB")).unsqueeze(0)
    with torch.inference_mode():
        return torch.softmax(model(left,right),dim=1)[0].cpu().numpy()
