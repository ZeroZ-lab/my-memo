"""
YouTube video downloader using yt-dlp
"""

import yt_dlp
from pathlib import Path
from typing import Tuple
import re


class YouTubeDownloader:
    """Handles downloading YouTube videos as audio files."""
    
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
    
    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for filesystem compatibility."""
        filename = re.sub(r'[<>"|?*]', '', filename)
        filename = re.sub(r'[:]', ' -', filename)
        return filename[:200]  # Limit length
    
    def download_video(self, url: str, download_video: bool = True, video_format: str = "best", audio_only: bool = False) -> Tuple[Path, str]:
        """
        Download YouTube video or audio.
        
        Args:
            url: YouTube video URL
            download_video: Whether to download video (True) or audio only (False)
            video_format: Video format preference ("best", "mp4", "webm", etc.)
            audio_only: Force audio download only
            
        Returns:
            Tuple of (file_path, video_title)
        """
        if audio_only or not download_video:
            # Audio download mode
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': str(self.output_dir / '%(title)s.%(ext)s'),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'wav',
                    'preferredquality': '192',
                }],
                'quiet': True,
                'no_warnings': True,
                'overwrites': False,
            }
            
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)
                    title = info.get('title', 'unknown')
                    sanitized_title = self._sanitize_filename(title)

                    expected_audio = self.output_dir / f"{sanitized_title}.wav"
                    if expected_audio.exists():
                        return expected_audio, sanitized_title
                    
                    ydl_opts['outtmpl'] = str(self.output_dir / f'{sanitized_title}.%(ext)s')
                    with yt_dlp.YoutubeDL(ydl_opts) as ydl_updated:
                        ydl_updated.download([url])
                    
                    audio_path = self.output_dir / f"{sanitized_title}.wav"
                    if not audio_path.exists():
                        for ext in ['mp3', 'm4a', 'wav']:
                            test_path = self.output_dir / f"{sanitized_title}.{ext}"
                            if test_path.exists():
                                audio_path = test_path
                                break
                    
                    return audio_path, sanitized_title
                    
            except Exception as e:
                raise RuntimeError(f"Failed to download audio: {str(e)}")
        
        else:
            # Video download mode
            ydl_opts = {
                'format': f'{video_format}[ext=mp4]/best[ext=mp4]/best',
                'outtmpl': str(self.output_dir / '%(title)s.%(ext)s'),
                'quiet': True,
                'no_warnings': True,
                'overwrites': False,
            }
            
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)
                    title = info.get('title', 'unknown')
                    sanitized_title = self._sanitize_filename(title)

                    # Determine expected file extension
                    ext = 'mp4'  # Default to mp4
                    expected_video = self.output_dir / f"{sanitized_title}.{ext}"
                    if expected_video.exists():
                        return expected_video, sanitized_title
                    
                    ydl_opts['outtmpl'] = str(self.output_dir / f'{sanitized_title}.%(ext)s')
                    with yt_dlp.YoutubeDL(ydl_opts) as ydl_updated:
                        ydl_updated.download([url])
                    
                    # Find the downloaded video file
                    video_path = None
                    for ext in ['mp4', 'mkv', 'webm', 'flv']:
                        test_path = self.output_dir / f"{sanitized_title}.{ext}"
                        if test_path.exists():
                            video_path = test_path
                            break
                    
                    if not video_path:
                        # Check for any file with the title
                        for file_path in self.output_dir.iterdir():
                            if file_path.stem == sanitized_title and file_path.suffix in ['.mp4', '.mkv', '.webm', '.flv', '.mov']:
                                video_path = file_path
                                break
                    
                    if not video_path:
                        raise FileNotFoundError(f"Downloaded video file not found for {sanitized_title}")
                    
                    return video_path, sanitized_title
                    
            except Exception as e:
                raise RuntimeError(f"Failed to download video: {str(e)}")