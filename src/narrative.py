"""Default local narrative; optional LLM wording uses only aggregate evidence."""
import logging
import os

logger = logging.getLogger(__name__)


def generate_narrative(result, snapshot, use_llm=False):
    lowest = min(result.pillars, key=lambda p: p.score)
    text = (f"Project health is {result.status.value} ({result.composite_score:.1f}/100). "
            f"{snapshot.overdue_tasks} open tasks are overdue. "
            f"The lowest scoring pillar is {lowest.name} ({lowest.score:.1f}/100). "
            "Review low-confidence inputs before acting.")
    if result.overrides:
        text += " Red override: " + "; ".join(result.overrides) + "."
    key = os.getenv("ANTHROPIC_API_KEY")
    model = os.getenv("PROJECT_HEALTH_AGENT_MODEL")
    if not (use_llm and key and model):
        return text, "rule-based"
    try:
        from anthropic import Anthropic, APIError
    except ImportError:
        logger.warning("Anthropic SDK unavailable. Using rule-based wording.")
        return text, "rule-based"
    try:
        # Never send workbook rows, project names, owners or raw comments.
        message = Anthropic(api_key=key, timeout=20, max_retries=0).messages.create(
            model=model, max_tokens=180,
            system="Rewrite the supplied aggregate assessment concisely. Preserve its status, numbers and uncertainty. Do not add facts.",
            messages=[{"role": "user", "content": text}],
        )
        rewritten = "\n".join(part.text for part in message.content if part.type == "text").strip()
        if rewritten:
            # Keep the authoritative deterministic assessment in every report.
            return text + "\n\nOptional LLM commentary: " + rewritten, "llm-augmented"
    except APIError:
        logger.warning("Anthropic request failed. Using rule-based wording.")
    return text, "rule-based"
