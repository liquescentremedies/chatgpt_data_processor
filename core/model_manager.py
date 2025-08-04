# core/model_manager.py
import logging
import os
from typing import Optional, Any, Dict

# Set up logger
logger = logging.getLogger(__name__)

# Optional imports
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

try:
    import google.generativeai as genai
    GOOGLE_GENAI_AVAILABLE = True
except ImportError:
    GOOGLE_GENAI_AVAILABLE = False

class ModelManager:
    _instance: Optional['ModelManager'] = None
    _models: Dict[str, Any] = {}
    _gemini_configured: bool = False

    def __new__(cls) -> 'ModelManager':
        if cls._instance is None:
            cls._instance = super(ModelManager, cls).__new__(cls)
        return cls._instance

    def get_model(self, model_name: str) -> Optional[Any]:
        """
        Get a model by name, loading it if it's not already cached.
        This method will delegate to the appropriate model loader.
        """
        if model_name in self._models:
            return self._models[model_name]

        if model_name.startswith('models/text-embedding'):
            # For Gemini, we configure it once and the 'model' is the genai module.
            # The model_name is used in the API call, not to load a different object.
            # So we can cache the genai object under a generic key like 'gemini_provider'.
            if 'gemini_provider' in self._models:
                return self._models['gemini_provider']
            
            if GOOGLE_GENAI_AVAILABLE:
                model = self._get_gemini_model(model_name)
                if model:
                    self._models['gemini_provider'] = model
                return model
            else:
                logger.warning("google-generativeai is not installed. Cannot load Gemini model.")
                return None
        else:
            # For SentenceTransformers, each model_name corresponds to a different model object.
            if SENTENCE_TRANSFORMERS_AVAILABLE:
                model = self._get_sentence_transformer_model(model_name)
                if model:
                    self._models[model_name] = model
                return model
            else:
                logger.warning("sentence-transformers is not installed. Cannot load SentenceTransformer model.")
                return None

    def _get_sentence_transformer_model(self, model_name: str) -> Optional[Any]:
        """Loads and caches a SentenceTransformer model."""
        logger.info(f"Loading sentence-transformer model: {model_name}")
        try:
            model = SentenceTransformer(model_name)
            return model
        except Exception as e:
            logger.error(f"Failed to load sentence-transformer model {model_name}: {e}")
            return None

    def _get_gemini_model(self, model_name: str) -> Optional[Any]:
        """Configures Gemini and returns the genai module object."""
        if not self._gemini_configured:
            logger.info("Configuring Gemini API key.")
            try:
                api_key = os.getenv('GOOGLE_API_KEY')
                if not api_key:
                    logger.error("GOOGLE_API_KEY environment variable not set")
                    return None
                genai.configure(api_key=api_key)
                self._gemini_configured = True
                logger.info("Gemini API key configured successfully.")
            except Exception as e:
                logger.error(f"Failed to configure Gemini: {e}")
                return None
        
        return genai

# Global instance of the model manager
model_manager = ModelManager()
