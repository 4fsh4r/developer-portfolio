import torch
import torch.nn.functional as F

class GradCAM:
    def __init__(self,model,target_layer):
        self.model=model;self.activations=None;self.gradients=None
        self.h1=target_layer.register_forward_hook(self._forward);self.h2=target_layer.register_full_backward_hook(self._backward)
    def _forward(self,module,inputs,output):self.activations=output
    def _backward(self,module,grad_input,grad_output):self.gradients=grad_output[0]
    def __call__(self,x,class_index=None):
        self.model.zero_grad(set_to_none=True);logits=self.model(x);idx=int(logits.argmax(1).item()) if class_index is None else int(class_index)
        logits[:,idx].sum().backward();weights=self.gradients.mean((2,3),keepdim=True)
        cam=F.relu((weights*self.activations).sum(1,keepdim=True));cam=F.interpolate(cam,size=x.shape[-2:],mode="bilinear",align_corners=False)[0,0]
        cam=(cam-cam.min())/(cam.max()-cam.min()+1e-8);return cam.detach(),logits.detach()
    def close(self):self.h1.remove();self.h2.remove()
