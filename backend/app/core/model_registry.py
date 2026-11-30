"""Startup model registry: artifacts are resolved and loaded once, not per request."""
from __future__ import annotations

from app.core.config import settings, resolve_model_dir
from ml.predict_regression import load_artifact


class ModelRegistry:
    def __init__(self) -> None:
        self.models: dict[str, object] = {}
        self.versions: dict[str, str] = {}
        self.features: dict[str, list[str]] = {}

    def load(self, name: str, artifact_name: str | None = None) -> None:
        artifact = load_artifact(artifact_name or name)
        self.models[name] = artifact["model"]
        self.versions[name] = artifact["model_version"]
        self.features[name] = artifact["features"]

    def is_ready(self, name: str) -> bool:
        return name in self.models

    def status(self) -> dict[str, dict[str, object]]:
        return {
            name: {
                "ready": True,
                "version": self.versions[name],
                "features": self.features[name],
                "artifact_dir": resolve_model_dir(),
            }
            for name in self.models
        }


registry = ModelRegistry()
