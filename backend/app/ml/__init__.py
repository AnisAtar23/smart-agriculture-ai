"""
Machine Learning package for Smart Agriculture AI Assistant.
Lazy loaded via PEP 562 to prevent circular dependencies and cold-start latency.
"""

def __getattr__(name: str):
    if name == "cnn_classifier":
        from app.ml.cnn_classifier import cnn_classifier
        return cnn_classifier
    elif name == "yolo_detector":
        from app.ml.yolo_detector import yolo_detector
        return yolo_detector
    elif name == "risk_model":
        from app.ml.risk_model import risk_model
        return risk_model
    elif name == "multihead_classifier":
        from app.ml.multihead_classifier import multihead_classifier
        return multihead_classifier
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")


__all__ = ["cnn_classifier", "yolo_detector", "risk_model", "multihead_classifier"]

