import torch
import torch.nn as nn
from typing import Dict, Optional


class TinyClassifier(nn.Module):
    def __init__(self, in_dim: int = 16, hidden: int = 32, classes: int = 2):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden),
            nn.ReLU(),
            nn.Linear(hidden, classes),
        )

    def forward(self, x):
        return self.net(x)


_model: Optional[nn.Module] = None
_device: str = "cpu"


def load_model(weights_path: Optional[str] = None, device: str = "cpu") -> nn.Module:
    """Load or initialize the model. If weights_path is provided, load state dict."""
    global _model, _device
    if _model is not None:
        return _model
    _device = device
    model = TinyClassifier()
    model.to(_device)
    model.eval()
    if weights_path:
        state = torch.load(weights_path, map_location=_device)
        model.load_state_dict(state)
    _model = model
    return _model


@torch.inference_mode()
def predict(features) -> Dict:
    """Run a forward pass and return prediction details.

    features can be a single list (len=in_dim) or a list of lists (batch)
    """
    model = load_model()
    x = torch.tensor(features, dtype=torch.float32, device=_device)
    if x.ndim == 1:
        x = x.unsqueeze(0)
    logits = model(x)
    probs = torch.softmax(logits, dim=-1)
    conf, pred = probs.max(dim=-1)
    return {
        "pred": pred.tolist(),
        "conf": conf.tolist(),
        "probs": probs.tolist(),
    }
