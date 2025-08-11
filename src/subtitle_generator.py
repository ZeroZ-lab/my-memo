"""
Subtitle file generation in SRT and VTT formats
"""

import re
from pathlib import Path
from typing import List, Dict, Any
from datetime import timedelta


class SubtitleGenerator:
    """Handles subtitle file generation in various formats"""
    
    def __init__(self):
        pass
    
    def _format_time(self, seconds: float) -> str:
        """Convert seconds to subtitle time format (HH:MM:SS,mmm)"""
        td = timedelta(seconds=seconds)
        total_seconds = int(td.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        secs = total_seconds % 60
        milliseconds = int((seconds - int(seconds)) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"
    
    def _format_time_vtt(self, seconds: float) -> str:
        """Convert seconds to WebVTT time format (HH:MM:SS.mmm)"""
        return self._format_time(seconds).replace(',', '.')
    
    def _clean_text(self, text: str) -> str:
        """Clean text for subtitle output"""
        # Remove extra whitespace and newlines
        text = re.sub(r'\s+', ' ', text.strip())
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        return text
    
    def _split_long_lines(self, text: str, max_length: int = 42) -> str:
        """Split long text into multiple lines for better readability"""
        if len(text) <= max_length:
            return text
        
        # Try to split at sentence boundaries first
        sentences = re.split(r'([.!?]+\s*)', text)
        if len(sentences) > 1:
            lines = []
            current_line = ""
            
            for sentence in sentences:
                if sentence.strip():
                    if len(current_line + sentence) <= max_length:
                        current_line += sentence
                    else:
                        if current_line:
                            lines.append(current_line.strip())
                        current_line = sentence
            
            if current_line:
                lines.append(current_line.strip())
            
            return '\n'.join(lines)
        
        # Fallback: split at word boundaries
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            if len(current_line + " " + word) <= max_length:
                current_line += (" " + word if current_line else word)
            else:
                if current_line:
                    lines.append(current_line.strip())
                current_line = word
        
        if current_line:
            lines.append(current_line.strip())
        
        return '\n'.join(lines)
    
    def generate_srt(self, segments: List[Dict[str, Any]]) -> str:
        """Generate SRT format subtitle content"""
        srt_content = []
        
        for segment in segments:
            segment_id = segment.get('id', len(srt_content) + 1)
            start_time = segment['start']
            end_time = segment['end']
            
            # Use translated text if available, otherwise original text
            text = segment.get('translated_text', segment.get('text', ''))
            text = self._clean_text(text)
            text = self._split_long_lines(text)
            
            srt_content.append(f"{segment_id}")
            srt_content.append(
                f"{self._format_time(start_time)} --> {self._format_time(end_time)}"
            )
            srt_content.append(text)
            srt_content.append("")  # Empty line between segments
        
        return "\n".join(srt_content).strip()
    
    def generate_vtt(self, segments: List[Dict[str, Any]], title: str = "Subtitles") -> str:
        """Generate WebVTT format subtitle content"""
        vtt_content = ["WEBVTT", f"Kind: captions", f"Language: {title}", ""]
        
        for segment in segments:
            start_time = segment['start']
            end_time = segment['end']
            
            # Use translated text if available, otherwise original text
            text = segment.get('translated_text', segment.get('text', ''))
            text = self._clean_text(text)
            text = self._split_long_lines(text)
            
            vtt_content.append(
                f"{self._format_time_vtt(start_time)} --> {self._format_time_vtt(end_time)}"
            )
            vtt_content.append(text)
            vtt_content.append("")
        
        return "\n".join(vtt_content).strip()
    
    def generate_subtitle(
        self, 
        segments: List[Dict[str, Any]], 
        output_path: Path, 
        format_type: str = "srt"
    ):
        """
        Generate subtitle file in specified format
        
        Args:
            segments: List of subtitle segments
            output_path: Path for output file
            format_type: 'srt' or 'vtt'
        """
        format_type = format_type.lower()
        
        if format_type == "srt":
            content = self.generate_srt(segments)
        elif format_type == "vtt":
            content = self.generate_vtt(segments)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
        
        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write file with UTF-8 encoding
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def load_subtitle(self, subtitle_path: Path) -> List[Dict[str, Any]]:
        """
        Load subtitle file (SRT or VTT) and convert to internal format
        
        Args:
            subtitle_path: Path to subtitle file
            
        Returns:
            List of segments in internal format
        """
        if not subtitle_path.exists():
            raise FileNotFoundError(f"Subtitle file not found: {subtitle_path}")
        
        content = subtitle_path.read_text(encoding='utf-8')
        
        if subtitle_path.suffix.lower() == '.vtt':
            return self._parse_vtt(content)
        else:
            return self._parse_srt(content)
    
    def _parse_time(self, time_str: str) -> float:
        """Parse subtitle time string to seconds"""
        time_str = time_str.replace(',', '.')
        parts = time_str.split(':')
        
        if len(parts) == 3:
            hours, minutes, seconds = parts
            return float(hours) * 3600 + float(minutes) * 60 + float(seconds)
        else:
            raise ValueError(f"Invalid time format: {time_str}")
    
    def _parse_srt(self, content: str) -> List[Dict[str, Any]]:
        """Parse SRT format subtitle content"""
        segments = []
        blocks = content.strip().split('\n\n')
        
        for block in blocks:
            lines = [line.strip() for line in block.split('\n') if line.strip()]
            if len(lines) >= 3:
                try:
                    segment_id = int(lines[0])
                    time_line = lines[1]
                    
                    # Parse time range
                    start_str, end_str = time_line.split(' --> ')
                    start_time = self._parse_time(start_str.strip())
                    end_time = self._parse_time(end_str.strip())
                    
                    # Get text (combine all remaining lines)
                    text = '\n'.join(lines[2:])
                    
                    segments.append({
                        'id': segment_id,
                        'start': start_time,
                        'end': end_time,
                        'text': text
                    })
                    
                except (ValueError, IndexError):
                    continue  # Skip malformed blocks
        
        return segments
    
    def _parse_vtt(self, content: str) -> List[Dict[str, Any]]:
        """Parse WebVTT format subtitle content"""
        lines = content.strip().split('\n')
        segments = []
        current_segment = None
        
        for line in lines:
            line = line.strip()
            
            if not line or line.startswith('WEBVTT') or line.startswith('Kind:') or line.startswith('Language:'):
                continue
            
            if '-->' in line:
                # Time line
                if current_segment:
                    segments.append(current_segment)
                
                time_part, text_part = line.split('-->', 1)
                start_str = time_part.strip()
                end_str = text_part.strip()
                
                start_time = self._parse_time(start_str)
                end_time = self._parse_time(end_str)
                
                current_segment = {
                    'id': len(segments) + 1,
                    'start': start_time,
                    'end': end_time,
                    'text': ''
                }
            
            elif current_segment and line:
                # Text line
                if current_segment['text']:
                    current_segment['text'] += '\n' + line
                else:
                    current_segment['text'] = line
        
        # Add last segment
        if current_segment and current_segment['text']:
            segments.append(current_segment)
        
        return segments