from typing import Dict, List, Optional
import ollama
from config import Config
from logger import logger

class ContentGenerator:
    def __init__(self):
        try:
            # Test Ollama connection
            ollama.list()
            self.available = True
            logger.info("Ollama connection successful")
        except Exception as e:
            logger.warning(f"Ollama not available: {str(e)}. Using placeholder generation.")
            self.available = False

    def generate_telugu_content(self, clean_text: str, version: str) -> Optional[str]:
        """Generate Telugu news content using Ollama LLM."""
        try:
            logger.info(f"Generating Telugu content for version: {version}")

            if not self.available:
                # Fallback to placeholder if Ollama not available
                telugu_content = f"[Telugu {version} version] {clean_text}"
                logger.info("Using placeholder generation (Ollama not available)")
                return telugu_content

            # Create version-specific prompts with EXPLICIT Telugu language constraints
            if version == "aggressive":
                prompt = f"""IMPORTANT: You MUST respond ONLY in Telugu script. Do NOT use Tamil, Hindi, Kannada, or any other language. 
Use ONLY the Telugu alphabet (అ ఆ ఇ ఈ ఉ ఊ ఋ ఌ ఎ ఏ ఐ ఒ ఓ ఔ ఙ ఞ ణ ఘ చ ఝ ఞ జ ఝ జ ఞ ట ఠ డ ఢ ణ త థ ద ధ న ప ఫ బ భ మ య ర ఱ ల ళ వ శ ష స హ).

Convert this English news article to Telugu using an aggressive, direct, and forceful tone. Be critical and bold.

English article:
{clean_text}

Respond ONLY with Telugu text. No English. No explanations. Only Telugu:"""
            else:  # general version
                prompt = f"""IMPORTANT: You MUST respond ONLY in Telugu script. Do NOT use Tamil, Hindi, Kannada, or any other language.
Use ONLY the Telugu alphabet (అ ఆ ఇ ఈ ఉ ఊ ఋ ఌ ఎ ఏ ఐ ఒ ఓ ఔ ఙ ఞ ణ ఘ చ ఝ ఞ జ ఝ జ ఞ ట ఠ డ ఢ ణ త థ ద ధ న ప ఫ బ భ మ య ర ఱ ల ళ వ శ ష స హ).

Convert this English news article to Telugu using a balanced, neutral, professional journalistic tone.

English article:
{clean_text}

Respond ONLY with Telugu text. No English. No explanations. Only Telugu:"""

            # Call Ollama API with retry logic
            max_retries = 2
            for attempt in range(max_retries):
                response = ollama.chat(
                    model=Config.AI_MODEL_NAME,
                    messages=[
                        {
                            'role': 'system',
                            'content': 'You are a professional Telugu journalist. You MUST respond ONLY in Telugu script. Never use Tamil, Hindi, Kannada, English, or any other language. Every response must be pure Telugu text using only the Telugu alphabet. This is critical - do not translate, do not mix languages, only write in Telugu.'
                        },
                        {
                            'role': 'user',
                            'content': prompt
                        }
                    ],
                    options={
                        'temperature': 0.7 if version == "general" else 0.9,
                        'top_p': 0.9,
                        'num_predict': 1000
                    }
                )

                telugu_content = response['message']['content'].strip()

                # Validate it's actually Telugu, not Tamil
                if self._is_telugu(telugu_content):
                    logger.info(f"Successfully generated Telugu content ({len(telugu_content)} characters)")
                    return telugu_content
                else:
                    logger.warning(f"Attempt {attempt + 1}: Generated content is not Telugu, retrying...")
                    if attempt < max_retries - 1:
                        continue
                    else:
                        logger.error(f"Failed to generate Telugu content after {max_retries} attempts. Got non-Telugu text.")
                        return None

        except Exception as e:
            logger.error(f"Error generating content: {str(e)}")
            return None

    def _is_telugu(self, text: str) -> bool:
        """Check if text is primarily Telugu script, not Tamil or other languages."""
        # Telugu script range: U+0C00 to U+0C7F
        # Tamil script range: U+0B80 to U+0BFF
        # Check character composition
        
        if not text:
            return False
        
        telugu_chars = 0
        tamil_chars = 0
        total_script_chars = 0
        
        for char in text:
            char_code = ord(char)
            # Telugu range
            if 0x0C00 <= char_code <= 0x0C7F:
                telugu_chars += 1
                total_script_chars += 1
            # Tamil range
            elif 0x0B80 <= char_code <= 0x0BFF:
                tamil_chars += 1
                total_script_chars += 1
        
        # Need at least 50 script characters to be confident
        if total_script_chars < 50:
            logger.warning(f"Text has too few script characters ({total_script_chars}) to validate language")
            return False
        
        # Should have at least 80% Telugu characters
        if telugu_chars > 0 and (telugu_chars / total_script_chars) >= 0.8:
            logger.info(f"Validated Telugu content: {telugu_chars} Telugu chars, {tamil_chars} Tamil chars")
            return True
        
        # Log what we found
        logger.error(f"Content validation failed: {telugu_chars} Telugu chars vs {tamil_chars} Tamil chars (ratio: {telugu_chars/total_script_chars if total_script_chars > 0 else 0:.2%})")
        return False

    def _is_tamil(self, text: str) -> bool:
        """Check if text is Tamil script (to detect incorrect language)."""
        tamil_chars = 0
        telugu_chars = 0
        
        for char in text:
            char_code = ord(char)
            if 0x0B80 <= char_code <= 0x0BFF:
                tamil_chars += 1
            elif 0x0C00 <= char_code <= 0x0C7F:
                telugu_chars += 1
        
        total = tamil_chars + telugu_chars
        if total == 0:
            return False
        
        return tamil_chars > telugu_chars

    def _clean_telugu_response(self, content: str) -> str:
        """Clean up the LLM response to ensure it's proper Telugu."""
        # Remove any leading/trailing English text
        lines = content.split('\n')
        telugu_lines = []

        for line in lines:
            line = line.strip()
            if line:
                # Check if line contains Telugu characters
                telugu_chars = any('\u0c00' <= char <= '\u0c7f' for char in line)
                if telugu_chars or not line.isascii():
                    telugu_lines.append(line)

        return '\n'.join(telugu_lines) if telugu_lines else content

    def generate_versions(self, clean_text: str) -> Dict[str, str]:
        """Generate both aggressive and general versions."""
        versions = {}
        for version in Config.OUTPUT_VERSIONS:
            content = self.generate_telugu_content(clean_text, version)
            if content:
                versions[version] = content
        return versions