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
