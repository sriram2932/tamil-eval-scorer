"""Tamil language evaluation toolkit.

Checks a Tamil response for script purity, mixed language, register
(formal written Tamil against colloquial spoken Tamil), fluency markers
and basic correctness flags, then scores it out of 100.
"""

from .scoring import Analysis, analyse, score_text

__all__ = ["Analysis", "analyse", "score_text"]
__version__ = "1.0.0"
