#!/usr/bin/env python3
"""
Debug script to test translation functionality
"""

import sys
import os
from dotenv import load_dotenv
from src.translator import SubtitleTranslator
from src.subtitle_generator import SubtitleGenerator

load_dotenv()

def test_translation():
    """Test translation with sample text"""
    print("🔍 Testing translation functionality...")
    
    # Load sample segments from the original SRT
    subtitle_gen = SubtitleGenerator()
    original_file = "downloads/LangChain vs LangGraph - A Tale of Two Frameworks_original.srt"
    
    if not os.path.exists(original_file):
        print(f"❌ File not found: {original_file}")
        return
    
    from pathlib import Path
    segments = subtitle_gen.load_subtitle(Path(original_file))
    print(f"📊 Loaded {len(segments)} segments for translation")
    
    # Take first few segments for testing
    test_segments = segments[:3]  # Test with first 3 segments
    
    print("\n📝 Original text:")
    for i, seg in enumerate(test_segments, 1):
        print(f"{i}. {seg['text'][:50]}...")
    
    # Test translation
    try:
        translator = SubtitleTranslator()
        translated_segments = translator.translate_subtitles(test_segments, target_language="zh")
        
        print(f"\n✅ Translation completed: {len(translated_segments)} segments")
        print("\n🌏 Translated text:")
        for i, seg in enumerate(translated_segments, 1):
            print(f"{i}. {seg.get('translated_text', 'EMPTY')}")
            
    except Exception as e:
        print(f"❌ Translation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_translation()