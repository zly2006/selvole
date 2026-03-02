"""Prompt validation"""

from config import MIN_PROMPT_LENGTH
from logger_config import logger


def validate_prompt(prompt: str) -> tuple[bool, str]:
    """
    Validate user prompt.

    Args:
        prompt: User input prompt

    Returns:
        (is_valid, message)
    """
    if not prompt:
        return False, "❌ 提示词不能为空"

    prompt = prompt.strip()

    if len(prompt) < MIN_PROMPT_LENGTH:
        return (
            False,
            f"❌ 提示词长度不足。要求至少{MIN_PROMPT_LENGTH}字，当前{len(prompt)}字",
        )

    # Check for meaningful content (not just repeated characters)
    if len(set(prompt)) < 15:
        return False, "❌ 提示词内容过于简单，请提供更详细的需求描述"

    logger.info(f"✅ 提示词验证通过: {len(prompt)}字")
    return True, prompt


def extract_prompt_from_command(text: str) -> str:
    """Extract prompt from /aitask command"""
    if text.startswith("/aitask "):
        return text[8:].strip()
    return text.strip()
