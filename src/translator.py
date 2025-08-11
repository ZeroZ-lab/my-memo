"""
Subtitle translation using LLM via LangGraph workflow
"""

import os
from typing import List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
try:
    from langchain_core.messages import SystemMessage, HumanMessage
except Exception:  # Fallback for older langchain versions
    from langchain.schema import SystemMessage, HumanMessage  # type: ignore

try:
    from openai import OpenAI  # New OpenAI SDK
except Exception:
    OpenAI = None  # type: ignore
from pydantic import BaseModel


class TranslationState(BaseModel):
    """State for translation workflow"""
    segments: List[Dict[str, Any]] = []
    target_language: str = "en"
    translated_segments: List[Dict[str, Any]] = []
    error: str = ""
    batch_size: int = 10


class SubtitleTranslator:
    """Handles subtitle translation using LLM"""
    
    def __init__(self, model_name: str | None = None):
        """
        Initialize translator with specified model
        
        Args:
            model_name: OpenAI model to use for translation
        """
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "OpenAI API key not found. Please set OPENAI_API_KEY environment variable."
            )
        
        # Support for custom base URL and model override via env
        base_url = os.getenv("OPENAI_BASE_URL")
        selected_model = os.getenv("OPENAI_MODEL", model_name or "gpt-4o-mini")
        
        self.selected_model = selected_model
        self.llm = ChatOpenAI(
            model=selected_model,
            temperature=0.3,
            openai_api_key=api_key,
            base_url=base_url if base_url else None
        )
        # Prefer direct OpenAI SDK if available to avoid compatibility issues
        self._openai_client = None
        if OpenAI is not None:
            try:
                self._openai_client = OpenAI(
                    api_key=api_key,
                    base_url=base_url if base_url else None,
                )
            except Exception:
                self._openai_client = None
        # Allow configuring batch size via env; fallback to model default of 10
        try:
            self.default_batch_size = int(os.getenv("TRANSLATION_BATCH_SIZE", "10"))
        except ValueError:
            self.default_batch_size = 10
    
    def _create_translation_prompt(self, target_language: str, expected_lines: int) -> str:
        """Build instruction string for the system message"""
        return (
            f"You are a professional subtitle translator. Translate to {target_language} accurately and naturally.\n"
            "Guidelines:\n"
            "- Maintain original meaning and tone\n"
            "- Keep lines concise for subtitle readability\n"
            "- Preserve technical terms and names when appropriate\n"
            f"- Return EXACTLY {expected_lines} lines, numbered 1..{expected_lines}, one translation per line\n"
            "- Do not add explanations or extra text\n\n"
            "Translate the following numbered lines one-by-one."
        )

    def _chat_complete(self, system_instructions: str, user_content: str) -> str:
        """Call LLM, preferring LangChain ChatOpenAI, fallback to OpenAI SDK with robust parsing"""
        # Primary path: LangChain ChatOpenAI
        try:
            messages = [SystemMessage(content=system_instructions), HumanMessage(content=user_content)]
            response = self.llm.invoke(messages)
            return getattr(response, "content", str(response))
        except Exception as primary_error:
            # Fallback: OpenAI SDK if available
            if self._openai_client is None:
                raise primary_error
            try:
                resp = self._openai_client.chat.completions.create(
                    model=self.selected_model,
                    messages=[
                        {"role": "system", "content": system_instructions},
                        {"role": "user", "content": user_content},
                    ],
                    temperature=0.3,
                )
                # Handle multiple possible response shapes
                if isinstance(resp, str):
                    return resp
                if hasattr(resp, "choices") and resp.choices:
                    choice0 = resp.choices[0]
                    # New SDK shape
                    if hasattr(choice0, "message") and getattr(choice0.message, "content", None):
                        return choice0.message.content
                    # Legacy/other providers
                    if hasattr(choice0, "text"):
                        return choice0.text
                if isinstance(resp, dict):
                    choices = resp.get("choices")
                    if choices:
                        choice0 = choices[0]
                        msg = choice0.get("message", {})
                        if "content" in msg:
                            return msg["content"]
                        if "text" in choice0:
                            return choice0["text"]
                # Last resort
                return str(resp)
            except Exception:
                # If fallback also fails, re-raise the primary error for clarity
                raise primary_error
    
    def _translate_batch(self, segments: List[Dict[str, Any]], target_language: str) -> List[Dict[str, Any]]:
        """Translate a batch of segments"""
        batch_text = "\n".join([f"{i+1}. {seg['text']}" for i, seg in enumerate(segments)])
        system_instructions = self._create_translation_prompt(target_language, expected_lines=len(segments))
        
        try:
            content = self._chat_complete(system_instructions, batch_text)
            translated_lines = [line.strip() for line in content.strip().split('\n') if line.strip()]
            if len(translated_lines) == 0:
                raise RuntimeError("Model returned empty translation content")
            
            # Parse translated text
            translated_segments = []
            for i, (original, translated_line) in enumerate(zip(segments, translated_lines)):
                # Extract text from numbered format if present
                translated_text = translated_line
                if translated_line.startswith(f"{i+1}. "):
                    translated_text = translated_line[len(f"{i+1}. ") :]
                
                translated_segments.append({
                    "id": original["id"],
                    "start": original["start"],
                    "end": original["end"],
                    "original_text": original["text"],
                    "translated_text": translated_text.strip()
                })
            
            # If model returned fewer lines than expected, signal mismatch explicitly
            if len(translated_segments) != len(segments):
                raise RuntimeError(
                    f"Translation count mismatch: {len(translated_segments)} vs {len(segments)}"
                )

            return translated_segments
            
        except Exception as e:
            raise RuntimeError(f"Translation failed: {str(e)}")
    
    def _create_translation_graph(self) -> StateGraph:
        """Create LangGraph workflow for translation"""
        
        def validate_input(state: TranslationState) -> TranslationState:
            """Validate input segments"""
            if not state.segments:
                state.error = "No segments provided for translation"
            return state
        
        def batch_segments(state: TranslationState) -> TranslationState:
            """Split segments into batches for processing"""
            # No state change here, just prepare for processing
            return state
        
        def translate_batches(state: TranslationState) -> TranslationState:
            """Translate segments in batches"""
            try:
                translated_segments = []
                segments = state.segments
                batch_size = state.batch_size or self.default_batch_size
                
                # Process in batches
                for i in range(0, len(segments), batch_size):
                    batch = segments[i:i + batch_size]
                    batch_translations = self._translate_batch(batch, state.target_language)
                    translated_segments.extend(batch_translations)
                
                state.translated_segments = translated_segments
                
            except Exception as e:
                state.error = str(e)
            
            return state
        
        def validate_translations(state: TranslationState) -> TranslationState:
            """Validate translation results"""
            # Do not overwrite a more specific error set earlier
            if state.error:
                return state
            if not state.translated_segments:
                state.error = "No translations generated"
            elif len(state.translated_segments) != len(state.segments):
                state.error = (
                    f"Translation count mismatch: {len(state.translated_segments)} vs {len(state.segments)}"
                )
            
            return state
        
        # Create workflow
        workflow = StateGraph(TranslationState)
        
        # Add nodes
        workflow.add_node("validate_input", validate_input)
        workflow.add_node("batch_segments", batch_segments)
        workflow.add_node("translate", translate_batches)
        workflow.add_node("validate", validate_translations)
        
        # Add edges
        workflow.add_edge("validate_input", "batch_segments")
        workflow.add_edge("batch_segments", "translate")
        workflow.add_edge("translate", "validate")
        workflow.add_edge("validate", END)
        
        # Set entry point
        workflow.set_entry_point("validate_input")
        
        return workflow
    
    def translate_subtitles(self, segments: List[Dict[str, Any]], target_language: str) -> List[Dict[str, Any]]:
        """
        Translate subtitle segments using LangGraph workflow
        
        Args:
            segments: List of subtitle segments with text to translate
            target_language: Target language for translation
            
        Returns:
            List of translated segments
        """
        # Create state
        state = TranslationState(
            segments=segments,
            target_language=target_language
        )
        
        # Create and run workflow
        workflow = self._create_translation_graph()
        app = workflow.compile()
        
        result = app.invoke(state)

        # LangGraph may return a plain dict or the original Pydantic model.
        if isinstance(result, TranslationState):
            final_state = result
        elif isinstance(result, dict):
            final_state = TranslationState(**result)
        else:
            raise RuntimeError("Unexpected result type from translation workflow")

        if final_state.error:
            raise RuntimeError(final_state.error)

        return final_state.translated_segments