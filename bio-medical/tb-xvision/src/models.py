from torch import nn
from torchvision.models import densenet121,DenseNet121_Weights,convnext_tiny,ConvNeXt_Tiny_Weights
from torchvision.models.detection import fasterrcnn_resnet50_fpn

class CXRClassifier(nn.Module):
    def __init__(self,num_classes=5,backbone="densenet121",pretrained=False):
        super().__init__()
        if backbone=="densenet121":
            m=densenet121(weights=DenseNet121_Weights.DEFAULT if pretrained else None);n=m.classifier.in_features;m.classifier=nn.Identity()
        elif backbone=="convnext_tiny":
            m=convnext_tiny(weights=ConvNeXt_Tiny_Weights.DEFAULT if pretrained else None);n=m.classifier[-1].in_features;m.classifier=nn.Identity()
        else:raise ValueError("backbone must be densenet121 or convnext_tiny")
        self.backbone_name=backbone;self.encoder=m;self.head=nn.Sequential(nn.Dropout(.35),nn.Linear(n,num_classes))
    def forward(self,x):return self.head(self.encoder(x))

def build_detector(num_classes):
    """Faster R-CNN; num_classes includes background class 0."""
    model=fasterrcnn_resnet50_fpn(weights=None,weights_backbone=None)
    in_features=model.roi_heads.box_predictor.cls_score.in_features
    from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
    model.roi_heads.box_predictor=FastRCNNPredictor(in_features,num_classes)
    return model
