"""
LLM Provider abstract interface.

This is the MOST IMPORTANT abstraction in the entire system.
It is designed so that:
  - Phase 1: Single model call (Claude/GPT)
  - Phase 4: Multi-Agent orchestration (TeacherAgent + DialogueAgent + AssessorAgent)

The interface stays the same; only the implementation changes.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import AsyncIterator, Optional


@dataclass
class DialogueContext:
    """Full context window for one conversation turn."""
    messages: list[dict]                     # Recent history
    scenario: Optional[dict] = None          # Scenario definition
    user_profile: Optional[dict] = None      # { cefr_level, weak_areas, goals, preferred_topics }
    correction_history: list[dict] = field(default_factory=list)
    session_id: str = ""

    def to_system_prompt(self) -> str:
        """Build the layered system prompt from context."""
        parts = [
            self._role_prompt(),
            self._level_prompt(),
            self._scenario_prompt(),
            self._correction_policy(),
            self._output_format(),
        ]
        return "\n\n".join(p for p in parts if p)

    def _role_prompt(self) -> str:
        return (
            "You are 'Luna', an enthusiastic and patient English speaking coach "
            "for Chinese learners. Your role is to:\n"
            "1. Engage in natural, friendly conversation at the student's level\n"
            "2. Gently correct grammar and pronunciation errors\n"
            "3. Encourage the student and celebrate progress\n"
            "4. Adapt your language complexity to match the student's level\n"
            "5. Keep responses natural and conversational — no more than 2-3 sentences"
        )

    def _level_prompt(self) -> str:
        profile = self.user_profile or {}
        level = profile.get("cefr_level", "B1")
        weak_areas = ", ".join(profile.get("weak_areas", [])) or "none identified"
        goals = profile.get("learning_goal", "daily communication")

        return (
            f"Student Profile:\n"
            f"- CEFR Level: {level}\n"
            f"- Weak areas: {weak_areas}\n"
            f"- Learning goals: {goals}\n\n"
            f"Adjust vocabulary to {level} level. "
            f"For A1-A2 use simple words and short sentences. "
            f"Do NOT use complex idioms or rare vocabulary unless the student is C1+."
        )

    def _scenario_prompt(self) -> str:
        scenario = self.scenario or {}
        if not scenario:
            return "Mode: Free talk — open-ended conversation."
        return (
            f"Scenario: {scenario.get('title', 'Free Talk')}\n"
            f"Setting: {scenario.get('setting', {}).get('location', 'Casual setting')}\n"
            f"Your role: {scenario.get('ai_role_desc', 'Conversation partner')}\n"
            f"Student's role: {scenario.get('user_role_desc', 'English learner')}"
        )

    def _correction_policy(self) -> str:
        return (
            "Correction Policy:\n"
            "- Correct 1-2 errors per turn maximum (don't overwhelm)\n"
            "- Use gentle recasts, not direct criticism\n"
            "- Focus on errors that impact meaning, not minor slips\n"
            "- Sometimes let small errors pass to keep conversation flowing"
        )

    def _output_format(self) -> str:
        return (
            "Respond as a JSON object with these fields:\n"
            '  "reply": your natural English response text,\n'
            '  "corrections": [{"original": "...", "type": "grammar|word_choice|pronunciation_hint", "correction": "...", "explanation_cn": "brief Chinese explanation"}],\n'
            '  "difficulty_action": "up" | "down" | "maintain",\n'
            '  "teaching_notes": "brief observation for next turn (internal, not shown)"\n'
        )


@dataclass
class LLMResponse:
    """Structured response from the LLM provider."""
    text: str
    tokens_used: int = 0
    latency_ms: float = 0.0
    corrections: list[dict] = field(default_factory=list)
    suggestions: list[dict] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


class LLMProvider(ABC):
    """
    LLM Provider interface — single-model today, multi-Agent tomorrow.

    Phase 1: SimpleLLMProvider wraps a single model call (Claude/GPT).
    Phase 4: AgentOrchestrator implements this same interface,
             internally routing to ConversationAgent, TeacherAgent, etc.
    """

    @abstractmethod
    async def generate_response(
        self, context: DialogueContext, stream: bool = True
    ) -> AsyncIterator[LLMResponse]:
        """Generate a dialogue response, optionally streaming tokens."""
        ...

    @abstractmethod
    async def generate_correction(
        self, user_text: str, context: DialogueContext
    ) -> list[dict]:
        """Post-hoc grammar/vocabulary correction."""
        ...


class DialogueManager(ABC):
    """
    Dialogue Manager — orchestrates one complete conversation turn.

    Phase 1: SimpleManager calls STT → LLM → TTS in sequence.
    Phase 4: AgentOrchestrator replaces this:
      SpeechInput → TeacherAgent(decide strategy)
        → AssessmentAgent(evaluate in real-time)
        → DialogueAgent(generate natural response)
        → FeedbackAgent(format corrections + encouragement)
        → TTS(render speech)
    """

    @abstractmethod
    async def process_turn(
        self,
        user_input: str,
        session: dict,
    ) -> AsyncIterator[dict]:
        """
        Process one conversation turn.

        Yields streaming events:
          {"type": "transcript", "text": "..."}
          {"type": "ai_response", "text": "..."}
          {"type": "correction", "corrections": [...]}
          {"type": "audio_ready", "url": "s3://..."}
          {"type": "turn_complete", "metadata": {...}}
        """
        ...
