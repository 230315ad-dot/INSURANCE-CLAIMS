"""Singleton loader — auto-trains if model missing. Backend never crashes."""
import os, pickle, logging

logger = logging.getLogger(__name__)
_model = _scaler = _features = None


def get_model():
    global _model, _scaler, _features
    if _model is not None:
        return _model, _scaler, _features

    from django.conf import settings
    mp, sp, fp = settings.MODEL_PATH, settings.SCALER_PATH, settings.FEATURE_NAMES_PATH

    if os.path.exists(mp):
        try:
            with open(mp,'rb') as f: _model = pickle.load(f)
            with open(sp,'rb') as f: _scaler = pickle.load(f)
            with open(fp,'rb') as f: _features = pickle.load(f)
            logger.info("Model loaded from disk.")
            return _model, _scaler, _features
        except Exception as e:
            logger.warning(f"Load failed: {e} — retraining.")

    logger.warning("Model not found — auto-training now...")
    try:
        from api.train_model import train
        _model, _scaler, _features = train()
        return _model, _scaler, _features
    except Exception as e:
        raise RuntimeError(f"Model unavailable: {e}")
