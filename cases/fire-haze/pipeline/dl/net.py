"""The spatial network, and the ablation that tests whether space is what helps.

INPUT is one day: (52, 61, 97) plus a land-mask channel, so 53 channels over the whole
domain. OUTPUT is (3, 61, 97) — fire probability at leads 1, 3 and 7 for every
position, scored only where there is land.

WHY THIS SHAPE
--------------
The existing LightGBM baseline predicts each cell from that cell's own 52 features.
It cannot see that the cell upwind is dry, or that a neighbour is already burning.
A convolution can. That difference is the entire experiment, so the architecture is
deliberately plain: nothing here is trying to be clever, because a fancy model that
wins tells you nothing about whether the neighbourhood mattered.

Dilations 1, 2, 4, 8 with 3x3 kernels give a receptive field of 31 cells, which at
0.25 degrees is about 850 km — the scale a synoptic system moves over a week, and
therefore the scale at which G-F2 predicts the gain should appear.

THE ABLATION IS THE SAME CLASS, NOT A STRAWMAN
----------------------------------------------
`kernel=1` collapses every convolution to a per-position operation: identical depth,
identical channel widths, identical parameter count per layer except for the 9x in the
kernel itself, same training schedule. It is the same function class applied to one
cell at a time. If it scores within 0.005 AUC of the full model, the field of view
contributed nothing and G-F5 fails — which is the control the rice case had to invent
after the fact.

Note what the ablation is NOT: it is not the tabular baseline. LightGBM on 4.7M
cell-days is a different and much better-sampled model. The ablation isolates the
neighbourhood at MATCHED sample count, 2,429 days either way, which is the only way to
attribute a difference to spatial context rather than to sample size.
"""

from __future__ import annotations

import torch
import torch.nn as nn

N_LEADS = 3


class SpatialFireNet(nn.Module):
    """Dilated 2-D CNN over the whole domain. kernel=1 gives the ablation."""

    def __init__(self, in_ch: int, width: int = 48, kernel: int = 3,
                 dilations: tuple[int, ...] = (1, 2, 4, 8)):
        super().__init__()
        self.kernel = kernel
        blocks = []
        c_in = in_ch
        for d in dilations:
            pad = ((kernel - 1) // 2) * d
            blocks += [
                nn.Conv2d(c_in, width, kernel_size=kernel, padding=pad, dilation=d),
                nn.BatchNorm2d(width),
                nn.GELU(),
            ]
            c_in = width
        self.trunk = nn.Sequential(*blocks)
        # a 1x1 head either way: the question is what the trunk was allowed to see
        self.head = nn.Sequential(
            nn.Conv2d(width, width, kernel_size=1),
            nn.GELU(),
            nn.Conv2d(width, N_LEADS, kernel_size=1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.head(self.trunk(x))          # logits, (B, 3, H, W)

    def receptive_field(self) -> int:
        rf = 1
        for m in self.trunk:
            if isinstance(m, nn.Conv2d):
                rf += (m.kernel_size[0] - 1) * m.dilation[0]
        return rf


def masked_bce(logits: torch.Tensor, target: torch.Tensor, land: torch.Tensor,
               pos_weight: torch.Tensor) -> torch.Tensor:
    """Binary cross-entropy over land positions only.

    Targets are -1 off land. Sea positions stay in the input so the convolution can
    see across water, but they carry no label and must not contribute to the loss —
    including them would train the model to predict "no fire" on 67% of the domain
    and inflate every metric.
    """
    m = land.unsqueeze(1).expand_as(target) & (target >= 0)
    if not m.any():
        return logits.sum() * 0.0
    loss = nn.functional.binary_cross_entropy_with_logits(
        logits[m], target[m].float(), pos_weight=pos_weight, reduction="mean")
    return loss


def device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")
