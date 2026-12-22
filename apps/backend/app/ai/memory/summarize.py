from app.ai.llm import LLMClient
from app.models.assistant_conversation import AssistantMessage
from app.models.enums import AssistantMessageRole

_SUMMARY_INSTRUCTION = """You compress earlier lines from a support chat for the assistant's memory.
Keep: ticket display IDs (TCK-####), user goals, decisions, and unanswered questions.
Omit: greetings alone, filler, and duplicate facts.
Write under 180 words as plain prose. Do not invent facts."""


def format_transcript(messages: list[AssistantMessage]) -> str:
    lines: list[str] = []
    for msg in messages:
        speaker = "User" if msg.role == AssistantMessageRole.USER else "Assistant"
        text = " ".join(msg.content.split())
        if text:
            lines.append(f"{speaker}: {text}")
    return "\n".join(lines)


def merge_summary(existing: str | None, new_part: str) -> str:
    new_part = new_part.strip()
    if not new_part:
        return (existing or "").strip()
    if not existing or not existing.strip():
        return new_part
    return f"{existing.strip()}\n\n{new_part}"


def summarize_transcript(client: LLMClient, transcript: str, *, existing_summary: str | None) -> str:
    if not transcript.strip():
        return (existing_summary or "").strip()

    prior = (existing_summary or "").strip()
    user_content = transcript
    if prior:
        user_content = f"Existing memory:\n{prior}\n\nNew lines to fold in:\n{transcript}"

    reply = client.complete(
        [
            {"role": "system", "content": _SUMMARY_INSTRUCTION},
            {"role": "user", "content": user_content},
        ]
    )
    return merge_summary(prior if prior else None, reply)