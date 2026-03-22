import json
import joblib
from pathlib import Path
from typing import Dict, List, Optional, Any
import numpy as np
from .config import (
    COUNT_VECTORIZER_PATH,
    FEATURE_VECTORIZER_PATH,
    FAMILY_MODEL_PATH,
    SVD_PATH,
    KMEANS_PATH,
    TOP_TOKENS_FAMILY_PATH,
    TOP_TOKENS_SAMPLES_PATH,
    LLM_BUNDLES_FAMILY_PATH,
    LLM_BUNDLES_SAMPLES_PATH,
)
from .schemas import FamilyPrediction


class ModelArtifactLoader:
    """Load and manage existing trained model artifacts."""

    def __init__(self):
        self.vectorizer = None
        self.family_model = None
        self.top_tokens_family = None
        self.llm_bundles_family = None
        self._load_artifacts()

    def _load_artifacts(self):
        """Load all required artifacts."""
        # Try to load the feature vectorizer
        if FEATURE_VECTORIZER_PATH.exists():
            self.vectorizer = joblib.load(FEATURE_VECTORIZER_PATH)
        elif COUNT_VECTORIZER_PATH.exists():
            self.vectorizer = joblib.load(COUNT_VECTORIZER_PATH)
        else:
            raise FileNotFoundError(
                f"No vectorizer found at {FEATURE_VECTORIZER_PATH} or {COUNT_VECTORIZER_PATH}"
            )

        # Load family model
        if not FAMILY_MODEL_PATH.exists():
            raise FileNotFoundError(f"Family model not found at {FAMILY_MODEL_PATH}")
        self.family_model = joblib.load(FAMILY_MODEL_PATH)

        # Load top tokens per family
        if TOP_TOKENS_FAMILY_PATH.exists():
            with open(TOP_TOKENS_FAMILY_PATH, "r") as f:
                self.top_tokens_family = json.load(f)

        # Load LLM bundles
        if LLM_BUNDLES_FAMILY_PATH.exists():
            with open(LLM_BUNDLES_FAMILY_PATH, "r") as f:
                self.llm_bundles_family = json.load(f)

    def vectorize_features(self, feature_list: List[str]) -> np.ndarray:
        """Convert feature list to vector using existing vectorizer."""
        if self.vectorizer is None:
            raise RuntimeError("Vectorizer not loaded")
        
        # Combine features into a single document-like string
        doc = " ".join(feature_list)
        return self.vectorizer.transform([doc]).toarray()[0]

    def predict_family(self, feature_vector: np.ndarray) -> FamilyPrediction:
        """Predict family from feature vector."""
        if self.family_model is None:
            raise RuntimeError("Family model not loaded")
        
        # Ensure correct shape
        if len(feature_vector.shape) == 1:
            feature_vector = feature_vector.reshape(1, -1)

        # Get prediction
        predicted_label = self.family_model.predict(feature_vector)[0]
        
        # Get probabilities
        proba = self.family_model.predict_proba(feature_vector)[0]
        classes = self.family_model.classes_
        confidence = proba.max()

        # Build top families dict
        top_families = {}
        for label, prob in zip(classes, proba):
            top_families[str(label)] = float(prob)

        return FamilyPrediction(
            predicted_family=str(predicted_label),
            confidence=float(confidence),
            top_families=top_families,
        )

    def vectorize_and_predict_family(
        self, feature_list: List[str]
    ) -> FamilyPrediction:
        """Vectorize features and predict family in one step."""
        vector = self.vectorize_features(feature_list)
        return self.predict_family(vector)

    def get_family_bundle(self, family: str) -> Optional[Dict[str, Any]]:
        """Get LLM bundle for a specific family."""
        if self.llm_bundles_family is None:
            return None
        return self.llm_bundles_family.get(family)

    def get_family_tokens(self, family: str) -> List[str]:
        """Get top tokens for a specific family."""
        if self.top_tokens_family is None:
            return []
        return self.top_tokens_family.get(family, [])

    def verify_models_loaded(self) -> bool:
        """Check if all required models are loaded."""
        return (
            self.vectorizer is not None
            and self.family_model is not None
        )


def get_loader() -> ModelArtifactLoader:
    """Get or create a model loader instance."""
    return ModelArtifactLoader()
