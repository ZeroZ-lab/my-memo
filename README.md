# YouTube Transcriber & Translator CLI

A powerful Python command-line tool that downloads YouTube videos, transcribes audio using OpenAI Whisper, and translates subtitles using Large Language Models via LangGraph workflow.

## Features

- **📥 YouTube Download**: Automatic video/audio download using yt-dlp
- **🎯 AI Transcription**: Accurate speech-to-text using OpenAI Whisper models
- **🌐 AI Translation**: Intelligent subtitle translation using OpenAI GPT models via LangGraph
- **📄 Multiple Formats**: Support for SRT and WebVTT subtitle formats
- **⚡ Batch Processing**: Efficient translation with configurable batch sizes
- **🎛️ Flexible CLI**: Comprehensive command-line interface with multiple options
- **🔄 Workflow Engine**: Built with LangGraph for robust state management

## Installation

### Prerequisites

- Python 3.9 or higher
- FFmpeg (for audio processing)
- UV package manager (recommended)

### Install with UV (Recommended)

```bash
# Install UV if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone https://github.com/yourusername/youtube-transcriber-cli.git
cd youtube-transcriber-cli

# Install dependencies with UV
uv sync

# Or install globally
uv pip install -e .
```

### Install with pip

```bash
# Install from source
pip install -e .

# Or install dependencies manually
pip install -e .
```

### Install FFmpeg

```bash
# On macOS:
brew install ffmpeg

# On Ubuntu/Debian:
sudo apt update && sudo apt install ffmpeg

# On Windows:
# Download from https://ffmpeg.org/download.html and add to PATH
```

### Environment Setup

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your OpenAI API key:
```bash
OPENAI_API_KEY=your_actual_api_key_here
```

## Usage

### Basic Usage

```bash
# Basic transcription and translation
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --language zh

# Transcribe only (no translation)
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --transcribe-only

# Translate existing subtitles
python main.py "path/to/subtitle.srt" --translate-only --language es
```

### Advanced Options

```bash
# Full command with all options
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" \
  --language zh \
  --source-lang en \
  --output-dir ./downloads \
  --format vtt \
  --model large \
  --transcribe-only
```

### Command Line Options

| Option | Short | Description | Default |
|--------|--------|-------------|---------|
| `--language` | `-l` | Target language for translation | `en` |
| `--source-lang` | `-s` | Source language for transcription | `auto` |
| `--output-dir` | `-o` | Output directory for files | `./downloads` |
| `--format` | `-f` | Subtitle format (srt/vtt) | `srt` |
| `--model` | `-m` | Whisper model size | `base` |
| `--video` | | Download video instead of audio | `False` |
| `--video-format` | | Video format preference | `best` |
| `--audio-only` | | Force audio download only | `False` |
| `--translate-only` | | Only translate existing subtitles | `False` |
| `--transcribe-only` | | Only transcribe without translation | `False` |

### Supported Languages

**Whisper Languages (Source)**: 
Auto-detect or specify any of 90+ languages including:
- `en` - English
- `zh` - Chinese
- `es` - Spanish
- `fr` - French
- `de` - German
- `ja` - Japanese
- `ko` - Korean
- `ru` - Russian

**Translation Languages (Target)**:
Any language supported by OpenAI GPT models

## Examples

### Example 1: Basic Chinese Translation (Audio)
```bash
python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --language zh
```

### Example 2: Download Video and Transcribe
```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --video --language zh
```

### Example 3: High-Quality Video Transcription
```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --video --model large --transcribe-only
```

### Example 4: Spanish Translation with Video
```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" \
  --video \
  --language es \
  --output-dir ./spanish_videos \
  --format vtt
```

### Example 5: Force Audio Download
```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --audio-only --language ja
```

## Output Files

The tool generates:
- `[video_name]_original.srt` - Original transcription
- `[video_name]_[language].srt` - Translated subtitles
- Audio file (`.wav`) - Downloaded audio

## Architecture

### Components

1. **YouTubeDownloader** (`src/downloader.py`)
   - Uses yt-dlp for video/audio download
   - Handles format conversion to WAV
   - Sanitizes filenames

2. **AudioTranscriber** (`src/transcriber.py`)
   - Uses OpenAI Whisper for speech-to-text
   - LangGraph workflow for robust transcription
   - Supports multiple model sizes

3. **SubtitleTranslator** (`src/translator.py`)
   - Uses OpenAI GPT via LangGraph for translation
   - Batch processing for efficiency
   - Context-aware translations

4. **SubtitleGenerator** (`src/subtitle_generator.py`)
   - Generates SRT and WebVTT formats
   - Handles line splitting for readability
   - Loads existing subtitle files

### LangGraph Workflows

The tool uses LangGraph for managing complex workflows:

- **Transcription Workflow**: Audio validation → Whisper processing → Result validation
- **Translation Workflow**: Input validation → Batch processing → Translation validation

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Required for translation | None |
| `OPENAI_BASE_URL` | Custom base URL for OpenAI-compatible APIs | `https://api.openai.com/v1` |
| `OPENAI_MODEL` | GPT model for translation | `gpt-3.5-turbo` |
| `TRANSLATION_BATCH_SIZE` | Segments per batch | `10` |

### Custom API Endpoints

The tool supports custom base URLs for OpenAI-compatible APIs:

```bash
# Use OpenAI-compatible proxy
export OPENAI_BASE_URL="https://api.openai-proxy.org/v1"

# Use local Ollama
export OPENAI_BASE_URL="http://localhost:11434/v1"

# Use Azure OpenAI
export OPENAI_BASE_URL="https://your-resource.openai.azure.com/openai/deployments/your-deployment"
```

### Whisper Models

Available model sizes:
- `tiny` - Fastest, least accurate
- `base` - Good balance (default)
- `small` - Better accuracy
- `medium` - High accuracy
- `large` - Best accuracy, slower

### Recent Updates

- **Python 3.9+**: Updated from 3.8+ to support latest packages
- **UV Package Manager**: Now uses modern UV instead of pip
- **Custom Base URLs**: Support for OpenAI-compatible APIs
- **Latest Dependencies**: All packages updated to latest versions

## Troubleshooting

### Common Issues

1. **"OpenAI API key not found"**
   - Ensure `.env` file exists with valid `OPENAI_API_KEY`

2. **"FFmpeg not found"**
   - Install FFmpeg system-wide or add to PATH

3. **"CUDA out of memory"**
   - Use smaller Whisper model: `--model base` or `--model small`

4. **Translation quality issues**
   - Try different GPT models: `--model gpt-4` (requires GPT-4 access)
   - Adjust batch size in `.env`: `TRANSLATION_BATCH_SIZE=5`

### Performance Tips

- Use `--model base` for faster processing
- Increase batch size for longer videos: `TRANSLATION_BATCH_SIZE=20`
- Use SSD storage for better I/O performance

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Acknowledgments

- [OpenAI Whisper](https://github.com/openai/whisper) for transcription
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) for YouTube downloads
- [LangGraph](https://github.com/langchain-ai/langgraph) for workflow management
- [LangChain](https://github.com/langchain-ai/langchain) for LLM integration