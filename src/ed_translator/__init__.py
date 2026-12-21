"""Package root for ed-translator."""

from .adapters.driving.translator import EdTranslator
from .bootstrap.container import create_translator
from .core.domain.exceptions import TranslationError

__version__ = "0.5.0"

__all__ = [
    "EdTranslator",
    "TranslationError",
    "__version__",
    "create_translator",
]
