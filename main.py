#!/usr/bin/env python3
"""
YouTube Transcriber & Translator CLI
A Python command-line tool that downloads YouTube videos, transcribes audio using Whisper,
and translates subtitles using LLM via LangGraph.
"""

import click
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

from src.downloader import YouTubeDownloader
from src.transcriber import AudioTranscriber
from src.translator import SubtitleTranslator
from src.subtitle_generator import SubtitleGenerator

load_dotenv()

@click.command()
@click.argument('url')
@click.option('--language', '-l', default='en', help='Target language for translation (default: en)')
@click.option('--source-lang', '-s', default='auto', help='Source language for transcription (default: auto)')
@click.option('--output-dir', '-o', default='./downloads', help='Output directory (default: ./downloads)')
@click.option('--format', '-f', type=click.Choice(['srt', 'vtt']), default='srt', help='Subtitle format (default: srt)')
@click.option('--model', '-m', default='base', help='Whisper model size (tiny/base/small/medium/large)')
@click.option('--video', is_flag=True, help='Download video instead of audio')  
@click.option('--video-format', default='best', help='Video format preference (default: best)')
@click.option('--audio-only', is_flag=True, help='Force audio download only')
@click.option('--translate-only', is_flag=True, help='Only translate existing subtitles')
@click.option('--transcribe-only', is_flag=True, help='Only transcribe without translation')
def main(url, language, source_lang, output_dir, format, model, video, video_format, audio_only, translate_only, transcribe_only):
    """
    Download YouTube video, transcribe audio, and translate subtitles.
    
    URL: YouTube video URL to process
    """
    try:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        if translate_only and transcribe_only:
            click.echo("Error: Cannot use both --translate-only and --transcribe-only")
            sys.exit(1)
        
        download_type = "video" if video else "audio"
        if audio_only:
            download_type = "audio"
            
        click.echo(f"🚀 Starting YouTube {download_type} transcription workflow...")
        click.echo(f"🔗 URL: {url}")
        click.echo(f"🌍 Target language: {language}")
        click.echo(f"📁 Output directory: {output_path}")
        if video and not audio_only:
            click.echo(f"🎬 Video format: {video_format}")
        
        # Initialize components
        downloader = YouTubeDownloader(output_path)
        transcriber = AudioTranscriber(model_name=model)
        translator = SubtitleTranslator()
        subtitle_gen = SubtitleGenerator()
        
        if not translate_only:
            # Step 1: Download video or audio
            click.echo(f"📥 Downloading {download_type}...")
            file_path, title = downloader.download_video(
                url, 
                download_video=video and not audio_only,
                video_format=video_format,
                audio_only=audio_only
            )
            click.echo(f"✅ Downloaded: {title}")
            
            # Step 2: Transcribe audio
            click.echo("🎯 Transcribing audio...")
            transcription = transcriber.transcribe(file_path, source_lang)
            click.echo(f"✅ Transcription complete ({len(transcription)} segments)")
            
            # Generate original subtitles
            original_subtitle_path = output_path / f"{title}_original.{format}"
            subtitle_gen.generate_subtitle(transcription, original_subtitle_path, format)
            click.echo(f"📝 Original subtitles saved: {original_subtitle_path}")
            
            if transcribe_only:
                click.echo("✅ Transcription complete! Skipping translation.")
                return
        
        # Step 3: Translate subtitles
        if not transcribe_only:
            click.echo("🌐 Translating subtitles...")
            
            if translate_only:
                # Load existing subtitle file
                subtitle_path = output_path / f"{Path(url).stem}.{format}"
                if not subtitle_path.exists():
                    click.echo(f"❌ Subtitle file not found: {subtitle_path}")
                    sys.exit(1)
                transcription = subtitle_gen.load_subtitle(subtitle_path)
            
            translated_transcription = translator.translate_subtitles(
                transcription, 
                target_language=language
            )
            
            # Generate translated subtitles
            translated_subtitle_path = output_path / f"{title}_{language}.{format}"
            subtitle_gen.generate_subtitle(translated_transcription, translated_subtitle_path, format)
            click.echo(f"🌐 Translated subtitles saved: {translated_subtitle_path}")
        
        click.echo("🎉 All tasks completed successfully!")
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        sys.exit(1)

if __name__ == '__main__':
    main()