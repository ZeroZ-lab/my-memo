"""
Audio transcription using Whisper and LangGraph workflow
"""

import whisper
from typing import List, Dict, Any
from langgraph.graph import StateGraph, END
from pydantic import BaseModel
import os


class TranscriptionState(BaseModel):
    """State for transcription workflow"""
    audio_path: str
    source_language: str = "auto"
    transcription_result: Dict[str, Any] = {}
    segments: List[Dict[str, Any]] = []
    error: str = ""


class AudioTranscriber:
    """Handles audio transcription using Whisper models"""
    
    def __init__(self, model_name: str = "base"):
        """
        Initialize the transcriber with specified Whisper model
        
        Args:
            model_name: Whisper model size (tiny/base/small/medium/large)
        """
        try:
            self.model = whisper.load_model(model_name)
        except Exception as e:
            raise RuntimeError(f"Failed to load Whisper model '{model_name}': {str(e)}")
    
    def _create_transcription_graph(self) -> StateGraph:
        """Create LangGraph workflow for transcription"""
        
        def load_audio(state: TranscriptionState) -> TranscriptionState:
            """Load and validate audio/video file"""
            if not os.path.exists(state.audio_path):
                state.error = f"Audio/video file not found: {state.audio_path}"
                return state
            
            # Check if file has supported extension
            supported_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.mp4', '.mkv', '.webm', '.mov', '.avi', '.flv']
            file_ext = os.path.splitext(state.audio_path)[1].lower()
            if file_ext not in supported_extensions:
                state.error = f"Unsupported file format: {file_ext}. Supported formats: {', '.join(supported_extensions)}"
                return state
                
            return state
        
        def transcribe_audio(state: TranscriptionState) -> TranscriptionState:
            """Transcribe audio using Whisper"""
            try:
                options = {
                    "language": None if state.source_language == "auto" else state.source_language,
                    "task": "transcribe",
                    "verbose": False
                }
                
                result = self.model.transcribe(state.audio_path, **options)
                
                state.transcription_result = result
                state.segments = [
                    {
                        "id": i,
                        "start": segment["start"],
                        "end": segment["end"],
                        "text": segment["text"].strip(),
                        "language": result.get("language", "unknown")
                    }
                    for i, segment in enumerate(result["segments"])
                ]
                
            except Exception as e:
                state.error = f"Transcription failed: {str(e)}"
            
            return state
        
        def validate_transcription(state: TranscriptionState) -> TranscriptionState:
            """Validate transcription results"""
            if not state.segments:
                state.error = "No transcription segments found"
            return state
        
        # Create workflow
        workflow = StateGraph(TranscriptionState)
        
        # Add nodes
        workflow.add_node("load_audio", load_audio)
        workflow.add_node("transcribe", transcribe_audio)
        workflow.add_node("validate", validate_transcription)
        
        # Add edges
        workflow.add_edge("load_audio", "transcribe")
        workflow.add_edge("transcribe", "validate")
        workflow.add_edge("validate", END)
        
        # Set entry point
        workflow.set_entry_point("load_audio")
        
        return workflow
    
    def transcribe(self, audio_path: str, source_language: str = "auto") -> List[Dict[str, Any]]:
        """
        Transcribe audio/video file using LangGraph workflow
        
        Args:
            audio_path: Path to audio or video file
            source_language: Source language for transcription
            
        Returns:
            List of transcription segments with timing and text
        """
        # Create state
        state = TranscriptionState(
            audio_path=str(audio_path),
            source_language=source_language
        )
        
        # Create and run workflow
        workflow = self._create_transcription_graph()
        app = workflow.compile()
        
        result = app.invoke(state)

        # LangGraph may return a plain dict or the original Pydantic model.
        if isinstance(result, TranscriptionState):
            final_state = result
        elif isinstance(result, dict):
            final_state = TranscriptionState(**result)
        else:
            raise RuntimeError("Unexpected result type from transcription workflow")

        if final_state.error:
            raise RuntimeError(final_state.error)

        return final_state.segments