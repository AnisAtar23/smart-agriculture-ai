"""
Hugging Face Spaces (Gradio + ZeroGPU) Entrypoint for Smart Agriculture AI Assistant.
Mounts the full FastAPI backend at root ('/', '/healthz', '/docs', '/api/v1/*')
while serving a lightweight Gradio status/GPU panel at '/gradio'.
"""

import os
import sys
import tempfile

# Ensure writable cache directories and safe CPU model loading before app imports
_CACHE_ROOT = "/tmp" if os.name != "nt" else tempfile.gettempdir()
if os.name != "nt":
    os.environ.setdefault("HOME", _CACHE_ROOT)
os.environ.setdefault("DEVICE", "cpu")
os.environ.setdefault("YOLO_CONFIG_DIR", os.path.join(_CACHE_ROOT, "Ultralytics"))
os.environ.setdefault("MPLCONFIGDIR", os.path.join(_CACHE_ROOT, "matplotlib"))
os.environ.setdefault("HF_HOME", os.path.join(_CACHE_ROOT, "huggingface"))
os.environ.setdefault("TORCH_HOME", os.path.join(_CACHE_ROOT, "torch"))

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")
if not os.path.isdir(BACKEND_DIR):
    BACKEND_DIR = os.path.abspath(os.path.join(ROOT_DIR, "..", "..", "backend"))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)


def _ensure_models(project_root: str) -> None:
    """Fetch ML weights from a Hugging Face Model repository when absent locally."""
    repo_id = os.environ.get("HF_MODEL_REPO_ID", "").strip()
    if not repo_id:
        return

    sentinels = (
        os.path.join(project_root, "backend", "models", "cnn", "best_model.pt"),
        os.path.join(project_root, "backend", "models", "stage1_crop_id", "mobilenetv3", "v1", "best_model.pt"),
        os.path.join(project_root, "backend", "models", "stage2_disease", "tomato", "v1", "best_model.pt"),
        os.path.join(project_root, "models", "yolo", "yolo_severity_detector.pt"),
        os.path.join(project_root, "models", "risk", "xgboost_risk_model.json"),
        os.path.join(project_root, "models", "tabular", "crop_recommender.joblib"),
    )
    if all(os.path.exists(path) for path in sentinels):
        return

    try:
        from huggingface_hub import snapshot_download
    except ImportError as exc:
        print(f"[HF Space] huggingface_hub unavailable; skipping model download: {exc}")
        return

    token = os.environ.get("HF_TOKEN") or None
    print(f"[HF Space] Downloading model weights from {repo_id} into {project_root}...")
    snapshot_download(
        repo_id=repo_id,
        repo_type="model",
        local_dir=project_root,
        allow_patterns=["backend/models/**", "models/**"],
        token=token,
    )
    print("[HF Space] Model weights ready.")


_ensure_models(PROJECT_ROOT)

import torch
import uvicorn

try:
    import spaces
    gpu_decorator = spaces.GPU(duration=60)
except Exception:
    def gpu_decorator(fn):
        return fn

try:
    import gradio as gr
except Exception:
    gr = None

from app.main import app as fastapi_app


@gpu_decorator
def check_compute_status() -> str:
    cuda_ok = torch.cuda.is_available()
    device_name = torch.cuda.get_device_name(0) if cuda_ok else "CPU"
    return f"Backend Online | PyTorch {torch.__version__} | Compute Device: {device_name}"


app = fastapi_app

if gr is not None:
    with gr.Blocks(title="Smart Agriculture AI Assistant API") as demo:
        gr.Markdown("# Smart Agriculture AI Assistant — Backend API")
        gr.Markdown(
            "FastAPI REST backend is active at `/api/v1/*` and interactive docs are at `/docs`."
        )
        status_out = gr.Textbox(label="Compute Runtime Status", value="Ready")
        check_btn = gr.Button("Check Compute Status")
        check_btn.click(fn=check_compute_status, inputs=[], outputs=[status_out])

    app = gr.mount_gradio_app(fastapi_app, demo, path="/gradio", ssr_mode=False)

    # Register ZeroGPU runtime hooks if launched inside Hugging Face ZeroGPU Space
    try:
        from spaces import zero as _zero
        if hasattr(_zero, "startup"):
            _zero.startup()
    except Exception as exc:
        print(f"[HF Space] ZeroGPU hook note: {exc}")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run(app, host="0.0.0.0", port=port, reload=False)
