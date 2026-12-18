import torch
from torchvision import transforms
from .models import CXRClassifier,build_detector

def load_classifier(checkpoint="artifacts/tb_classifier.pt",device=None):
    device=device or ("cuda" if torch.cuda.is_available() else "cpu")
    payload=torch.load(checkpoint,map_location=device,weights_only=False)
    model=CXRClassifier(payload["classes"],payload["backbone"],False).to(device)
    model.load_state_dict(payload["model"]);model.eval()
    return model,device

@torch.inference_mode()
def classify(image,checkpoint="artifacts/tb_classifier.pt"):
    model,device=load_classifier(checkpoint)
    tf=transforms.Compose([transforms.Resize((384,384)),transforms.Grayscale(3),transforms.ToTensor(),transforms.Normalize([.485]*3,[.229]*3)])
    x=tf(image.convert("L")).unsqueeze(0).to(device)
    return torch.softmax(model(x),dim=1)[0].cpu().numpy()

def load_detector(checkpoint="artifacts/tb_detector.pt",device=None):
    device=device or ("cuda" if torch.cuda.is_available() else "cpu")
    payload=torch.load(checkpoint,map_location=device,weights_only=False)
    model=build_detector(payload["classes"]).to(device);model.load_state_dict(payload["model"]);model.eval()
    return model,device

@torch.inference_mode()
def detect(image,checkpoint="artifacts/tb_detector.pt",threshold=.5):
    model,device=load_detector(checkpoint)
    from torchvision.transforms.functional import to_tensor,resize
    x=to_tensor(resize(image.convert("RGB"),[512,512])).to(device)
    result=model([x])[0]
    keep=result["scores"]>=threshold
    return {k:v[keep].cpu().numpy() for k,v in result.items()}
