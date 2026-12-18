import torch
from torch import nn
from torchvision.models import convnext_tiny, ConvNeXt_Tiny_Weights

class ConvBlock(nn.Module):
    def __init__(self, cin, cout):
        super().__init__()
        self.net=nn.Sequential(nn.Conv2d(cin,cout,3,padding=1,bias=False),nn.BatchNorm2d(cout),nn.ReLU(inplace=True),
                               nn.Conv2d(cout,cout,3,padding=1,bias=False),nn.BatchNorm2d(cout),nn.ReLU(inplace=True))
    def forward(self,x): return self.net(x)

class UNet(nn.Module):
    """Compact U-Net baseline for plantar-region segmentation."""
    def __init__(self,in_channels=3,out_channels=1,base=32):
        super().__init__()
        self.e1=ConvBlock(in_channels,base); self.e2=ConvBlock(base,base*2); self.e3=ConvBlock(base*2,base*4); self.e4=ConvBlock(base*4,base*8)
        self.pool=nn.MaxPool2d(2); self.bridge=ConvBlock(base*8,base*16)
        self.up4=nn.ConvTranspose2d(base*16,base*8,2,2); self.d4=ConvBlock(base*16,base*8)
        self.up3=nn.ConvTranspose2d(base*8,base*4,2,2); self.d3=ConvBlock(base*8,base*4)
        self.up2=nn.ConvTranspose2d(base*4,base*2,2,2); self.d2=ConvBlock(base*4,base*2)
        self.up1=nn.ConvTranspose2d(base*2,base,2,2); self.d1=ConvBlock(base*2,base)
        self.out=nn.Conv2d(base,out_channels,1)
    def forward(self,x):
        a=self.e1(x); b=self.e2(self.pool(a)); c=self.e3(self.pool(b)); d=self.e4(self.pool(c)); z=self.bridge(self.pool(d))
        z=self.d4(torch.cat([self.up4(z),d],1)); z=self.d3(torch.cat([self.up3(z),c],1))
        z=self.d2(torch.cat([self.up2(z),b],1)); z=self.d1(torch.cat([self.up1(z),a],1))
        return self.out(z)

class BilateralConvNeXt(nn.Module):
    """Shared-weight left/right encoder with feature-difference fusion."""
    def __init__(self,num_classes=2,pretrained=False):
        super().__init__()
        weights=ConvNeXt_Tiny_Weights.DEFAULT if pretrained else None
        backbone=convnext_tiny(weights=weights)
        self.encoder=backbone.features
        self.pool=nn.AdaptiveAvgPool2d(1)
        self.fusion=nn.Sequential(nn.Linear(768*3,512),nn.LayerNorm(512),nn.GELU(),nn.Dropout(.35),nn.Linear(512,num_classes))
    def encode(self,x): return self.pool(self.encoder(x)).flatten(1)
    def forward(self,left,right):
        l=self.encode(left); r=self.encode(right)
        return self.fusion(torch.cat([l,r,torch.abs(l-r)],dim=1))
