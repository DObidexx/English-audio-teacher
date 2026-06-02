"""Domain interfaces — all AI provider abstractions."""
from .llm_provider import LLMProvider, DialogueManager, DialogueContext, LLMResponse
from .stt_provider import SpeechToTextProvider, STTResult
from .tts_provider import TextToSpeechProvider, TTSResult
from .assessment_provider import AssessmentProvider, AssessmentResult, PronunciationScore

__all__ = [
    "LLMProvider",
    "DialogueManager",
    "DialogueContext",
    "LLMResponse",
    "SpeechToTextProvider",
    "STTResult",
    "TextToSpeechProvider",
    "TTSResult",
    "AssessmentProvider",
    "AssessmentResult",
    "PronunciationScore",
]
