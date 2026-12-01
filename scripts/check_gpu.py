"""Check that PyTorch is installed and can use the NVIDIA GPU.

Run with:  uv run python scripts/check_gpu.py
"""

import sys

import torch


def main() -> int:
    print(f"Python  {sys.version.split()[0]}")
    print(f"PyTorch {torch.__version__}")

    if not torch.cuda.is_available():
        print("GPU: NOT available - PyTorch will run on the CPU (slower, but works).")
        return 1

    props = torch.cuda.get_device_properties(0)
    print(f"GPU: {props.name}, {props.total_memory / 1024**3:.1f} GB memory, CUDA {torch.version.cuda}")

    # Tiny real computation on the GPU, to prove it works end to end.
    a = torch.randn(2000, 2000, device="cuda")
    b = a @ a.T
    torch.cuda.synchronize()
    print(f"Test matrix multiply on GPU: OK (result shape {tuple(b.shape)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
