"""Pronunciation & fluency assessment provider interface."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class PronunciationScore:
    phoneme: str
    word: str
    score: float            # 0-100
    accuracy_score: float
    native_language_influence: str = ""
    suggested_practice: str = ""


@dataclass
class AssessmentResult:
    total_score: float                      # 0-100
    fluency_score: float
    pronunciation_score: float
    vocabulary_score: float
    grammar_score: float
    completion_score: float
    pronunciation_details: list[PronunciationScore] = field(default_factory=list)
    summary: str = ""


class AssessmentProvider(ABC):
    """
    Assessment Provider.
    - MVP: Azure Pronunciation Assessment API
    - Long-term: Self-hosted Wav2Vec2 + GOP scoring
    """

    @abstractmethod
    async def assess_audio(
        self,
        audio_path: str,
        reference_text: Optional[str] = None,
    ) -> AssessmentResult:
        """Evaluate pronunciation/fluency from an audio file."""
        ...

    @abstractmethod
    async def assess_grammar(self, text: str) -> list[dict]:
        """Check grammar and return correction suggestions."""
        ...
