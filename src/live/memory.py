"""GPU memory: cap what MLX keeps cached, hand cached memory back when idle, keep the
translator's weights resident. Used by both processes (the engine's .venv-nemo and the app's
.venv-mt); each part is skipped where its library is not loaded.

Why (2026-12-14): the app is ~18 GB after loading and grew to ~32 GB during a service, then sat
there between services and was swapped out (14 GB of swap overnight). The growth is the
libraries' caches: MLX keeps freed buffers up to its memory limit (~28 GB on a 36 GB Mac) and
PyTorch's MPS allocator keeps its own; nothing capped or emptied them. mlx_lm also wires the
model only while it generates and unwires it after, so idle weights could be paged out (the
27 s first phrase after a pause)."""
from __future__ import annotations

import gc
import sys
import threading

MB = 1 << 20


def _mx():
    return sys.modules.get("mlx.core")


def limit_cache(mb: float) -> bool:
    """Cap the MLX buffer cache at `mb` MB (0 or less: leave MLX's default). Freed buffers past
    the cap go back to the system at once instead of being kept for reuse."""
    if not mb or mb <= 0:
        return False
    try:
        import mlx.core as mx
    except Exception:                                   # noqa: BLE001 - no MLX in this venv
        return False
    mx.set_cache_limit(int(mb * MB))
    return True


def pin(mb: float) -> int | None:
    """Keep up to `mb` MB of MLX memory wired (resident, never paged out) between generations
    too: mlx_lm raises the wired limit while it generates and restores the previous one after,
    so this becomes the floor it returns to. Capped at the device's recommended working set.
    Returns the limit set in bytes, or None."""
    if not mb or mb <= 0:
        return None
    mx = _mx()
    if mx is None:
        return None
    try:
        cap = int(mx.device_info().get("max_recommended_working_set_size", 0)) or None
        want = int(mb * MB)
        want = min(want, cap) if cap else want
        mx.set_wired_limit(want)
        return want
    except Exception:                                   # noqa: BLE001 - older MLX / no Metal
        return None


def cached_mb() -> dict:
    """What the libraries hold in their caches now (MB), for logs and the bench."""
    out = {}
    mx = _mx()
    if mx is not None:
        try:
            out["mlx_active"] = round(mx.get_active_memory() / MB)
            out["mlx_cache"] = round(mx.get_cache_memory() / MB)
        except Exception:                               # noqa: BLE001
            pass
    torch = sys.modules.get("torch")
    if torch is not None:
        try:
            if torch.backends.mps.is_available():
                out["mps_alloc"] = round(torch.mps.current_allocated_memory() / MB)
                out["mps_driver"] = round(torch.mps.driver_allocated_memory() / MB)
        except Exception:                               # noqa: BLE001
            pass
    return out


def release(lock: threading.Lock | None = None) -> dict:
    """Hand cached GPU memory back to the system: Python garbage, MLX's buffer cache and
    PyTorch's MPS cache. The models stay loaded. `lock`: held around the PyTorch part (the
    recogniser's lock), so it never runs during a recognition. Returns cached_mb() before."""
    before = cached_mb()
    gc.collect()
    mx = _mx()
    if mx is not None:
        try:
            mx.clear_cache()
        except Exception:                               # noqa: BLE001
            pass
    torch = sys.modules.get("torch")
    if torch is not None:
        try:
            if torch.backends.mps.is_available():
                if lock is not None:
                    with lock:
                        torch.mps.empty_cache()
                else:
                    torch.mps.empty_cache()
        except Exception:                               # noqa: BLE001
            pass
    return before
