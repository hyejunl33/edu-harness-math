"""Shared PyTorch device & dtype detection for Colab (CUDA) and Apple Silicon (MPS)."""

from __future__ import annotations

from typing import Any


def detect_torch_device_and_dtype() -> tuple[str, Any]:
    """Return optimal device string ('cuda' | 'mps' | 'cpu') and torch dtype."""
    import torch

    if torch.cuda.is_available():
        return "cuda", torch.bfloat16
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps", torch.bfloat16
    return "cpu", torch.float32
