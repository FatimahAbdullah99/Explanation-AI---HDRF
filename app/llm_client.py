"""LLM client using AsyncOpenAI for DeepSeek API."""
import json
import logging
from typing import Dict, Optional
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.schemas import ExplainFitResponse
from app.prompt_templates import get_system_prompt, get_user_prompt
from app.utils import heuristic_fallback

logger = logging.getLogger(__name__)

# Initialize AsyncOpenAI client
client = AsyncOpenAI(
    api_key=settings.OPENAI_API_KEY,
    base_url=settings.OPENAI_BASE_URL,
)


def repair_json(json_str: str) -> str:
    """Attempt to repair malformed JSON string.
    
    Args:
        json_str: Potentially malformed JSON string
    
    Returns:
        Repaired JSON string
    """
    # Remove markdown code blocks if present
    json_str = json_str.strip()
    if json_str.startswith("```"):
        lines = json_str.split("\n")
        json_str = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])
    json_str = json_str.strip()
    
    # Try to find JSON object boundaries
    start_idx = json_str.find("{")
    end_idx = json_str.rfind("}")
    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
        json_str = json_str[start_idx:end_idx + 1]
    
    return json_str


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=2, max=10))
async def _call_llm(system_prompt: str, user_prompt: str) -> str:
    """Call LLM with retry logic.
    
    Args:
        system_prompt: System prompt
        user_prompt: User prompt
    
    Returns:
        LLM response text
    
    Raises:
        Exception: If LLM call fails after retries
    """
    try:
        response = await client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"},  # Force JSON output
        )
        
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Empty response from LLM")
        
        return content.strip()
    
    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        raise


def parse_llm_response(response_text: str, language: str) -> Optional[Dict]:
    """Parse and validate LLM response.
    
    Args:
        response_text: Raw response from LLM
        language: Language code for error messages
    
    Returns:
        Parsed JSON dict or None if parsing fails
    """
    try:
        # Try direct parsing first
        parsed = json.loads(response_text)
        return parsed
    except json.JSONDecodeError:
        # Try repairing
        try:
            repaired = repair_json(response_text)
            parsed = json.loads(repaired)
            return parsed
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"Failed to parse LLM response: {e}")
            logger.debug(f"Response text: {response_text[:500]}")
            return None


async def generate_explanation(
    user_text: str,
    job_text: str,
    language: str = "ar"
) -> ExplainFitResponse:
    """Generate job fit explanation using LLM.
    
    Args:
        user_text: User profile text
        job_text: Job description text
        language: Language code ("ar" or "en")
    
    Returns:
        ExplainFitResponse with analysis results
    """
    # Validate settings
    try:
        settings.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return heuristic_fallback(user_text, job_text, language)
    
    # Get prompts
    system_prompt = get_system_prompt(language)
    user_prompt = get_user_prompt(user_text, job_text, language)
    
    try:
        # Call LLM
        response_text = await _call_llm(system_prompt, user_prompt)
        
        # Parse response
        parsed = parse_llm_response(response_text, language)
        
        if parsed is None:
            # Try one repair call
            logger.warning("Initial parse failed, attempting repair call...")
            try:
                repair_prompt = user_prompt + "\n\nPlease output ONLY valid JSON, no extra text."
                repair_response = await _call_llm(system_prompt, repair_prompt)
                parsed = parse_llm_response(repair_response, language)
            except Exception as repair_error:
                logger.error(f"Repair call also failed: {repair_error}")
                parsed = None
        
        if parsed is None:
            # Fallback to heuristic
            logger.warning("LLM parsing failed, using heuristic fallback")
            return heuristic_fallback(user_text, job_text, language)
        
        # Validate and build response
        try:
            response = ExplainFitResponse(**parsed)
            # Add warning if using LLM fallback would have been better
            if not response.warnings:
                response.warnings = []
            
            return response
        
        except Exception as validation_error:
            logger.error(f"Response validation failed: {validation_error}")
            logger.debug(f"Parsed data: {parsed}")
            return heuristic_fallback(user_text, job_text, language)
    
    except Exception as e:
        logger.error(f"LLM generation failed: {e}")
        return heuristic_fallback(user_text, job_text, language)

