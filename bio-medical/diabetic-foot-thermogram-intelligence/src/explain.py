import torch
import torch.nn.functional as F

class GradCAM:
    """Small Grad-CAM utility. Pass a target convolutional module from the model."""
    def __init__(self, model, target_layer):
        self.model=model; self.activations=None; self.gradients=None
        self.fwd=target_layer.register_forward_hook(self._save_activation)
        self.bwd=target_layer.register_full_backward_hook(self._save_gradient)
    def _save_activation(self,module,inputs,output): self.activations=output
    def _save_gradient(self,module,grad_input,grad_output): self.gradients=grad_output[0]
    def __call__(self, inputs, class_index=None):
        self.model.zero_grad(set_to_none=True); logits=self.model(*inputs) if isinstance(inputs,tuple) else self.model(inputs)
        idx=int(logits.argmax(1).item()) if class_index is None else int(class_index)
        logits[:,idx].sum().backward()
        weights=self.gradients.mean(dim=(2,3),keepdim=True)
        cam=F.relu((weights*self.activations).sum(1,keepdim=True))
        cam=F.interpolate(cam,size=(inputs[0] if isinstance(inputs,tuple) else inputs).shape[-2:],mode="bilinear",align_corners=False)
        cam=cam[0,0]; return (cam-cam.min())/(cam.max()-cam.min()+1e-8),logits.detach()
    def close(self): self.fwd.remove(); self.bwd.remove()
