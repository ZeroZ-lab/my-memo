# YouTube 转录与翻译 CLI

一个强大的 Python 命令行工具，可下载 YouTube 视频，使用 OpenAI Whisper 转录音频，并通过 LangGraph 工作流使用大语言模型翻译字幕。

## 功能特点

- **📥 YouTube 下载**：使用 yt-dlp 自动下载视频/音频
- **🎯 AI 转录**：使用 OpenAI Whisper 模型进行准确的语音转文字
- **🌐 AI 翻译**：通过 LangGraph 使用 GPT 模型进行智能字幕翻译
- **📄 多格式支持**：支持 SRT 和 WebVTT 字幕格式
- **⚡ 批量处理**：可配置的批量翻译，提高处理效率
- **🎛️ 灵活 CLI**：提供全面的命令行选项
- **🔄 工作流引擎**：使用 LangGraph 进行稳健的状态管理

## 安装

### 前置要求

- Python 3.9 或更高版本
- FFmpeg（用于音频处理）
- UV 包管理器（推荐）

### 使用 UV 安装（推荐）

```bash
# 安装 UV（如果尚未安装）
curl -LsSf https://astral.sh/uv/install.sh | sh

# 克隆仓库
git clone https://github.com/yourusername/youtube-transcriber-cli.git
cd youtube-transcriber-cli

# 使用 UV 安装依赖
uv sync

# 或全局安装
uv pip install -e .
```

### 使用 pip 安装

```bash
# 从源码安装
pip install -e .

# 或手动安装依赖
pip install -e .
```

### 安装 FFmpeg

```bash
# macOS:
brew install ffmpeg

# Ubuntu/Debian:
sudo apt update && sudo apt install ffmpeg

# Windows:
# 从 https://ffmpeg.org/download.html 下载并添加到 PATH
```

### 环境配置

1. 复制示例环境文件：
```bash
cp .env.example .env
```

2. 编辑 `.env` 并添加您的 OpenAI API 密钥：
```bash
OPENAI_API_KEY=您的实际API密钥
```

## 使用方法

### 基本用法

```bash
# 基本转录和翻译
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --language zh

# 仅转录（不翻译）
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --transcribe-only

# 翻译现有字幕
python main.py "path/to/subtitle.srt" --translate-only --language es
```

### 高级选项

```bash
# 使用所有选项的完整命令
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" \
  --language zh \
  --source-lang en \
  --output-dir ./downloads \
  --format vtt \
  --model large \
  --transcribe-only
```

### 命令行选项

| 选项 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--language` | `-l` | 翻译目标语言 | `en` |
| `--source-lang` | `-s` | 转录源语言 | `auto` |
| `--output-dir` | `-o` | 输出目录 | `./downloads` |
| `--format` | `-f` | 字幕格式 (srt/vtt) | `srt` |
| `--model` | `-m` | Whisper 模型大小 | `base` |
| `--video` | | 下载视频而非音频 | `False` |
| `--video-format` | | 视频格式偏好 | `best` |
| `--audio-only` | | 强制仅下载音频 | `False` |
| `--translate-only` | | 仅翻译现有字幕 | `False` |
| `--transcribe-only` | | 仅转录不翻译 | `False` |

### 支持语言

**Whisper 语言（源语言）**：
自动检测或指定90+种语言，包括：
- `zh` - 中文
- `en` - 英语
- `ja` - 日语
- `ko` - 韩语
- `es` - 西班牙语
- `fr` - 法语
- `de` - 德语
- `ru` - 俄语

**翻译语言（目标语言）**：
OpenAI GPT 模型支持的任何语言

## 使用示例

### 示例1：中文翻译
```bash
python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --language zh
```

### 示例2：高质量转录
```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --model large --transcribe-only
```

### 示例3：西班牙语翻译与自定义输出
```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" \
  --language es \
  --output-dir ./spanish_videos \
  --format vtt
```

## 输出文件

工具会生成：
- `[视频名称]_original.srt` - 原始转录
- `[视频名称]_[语言].srt` - 翻译字幕
- 视频文件 (`.mp4`/`.mkv`等) - 下载的视频（如果指定了--video）
- 音频文件 (`.wav`) - 下载的音频（默认或--audio-only）

## 架构设计

### 组件模块

1. **YouTubeDownloader** (`src/downloader.py`)
   - 使用 yt-dlp 进行视频/音频下载
   - 处理格式转换为 WAV
   - 清理文件名

2. **AudioTranscriber** (`src/transcriber.py`)
   - 使用 OpenAI Whisper 进行语音转文字
   - LangGraph 工作流确保稳健转录
   - 支持多种模型尺寸

3. **SubtitleTranslator** (`src/translator.py`)
   - 通过 LangGraph 使用 OpenAI GPT 进行翻译
   - 批量处理提高效率
   - 上下文感知翻译

4. **SubtitleGenerator** (`src/subtitle_generator.py`)
   - 生成 SRT 和 WebVTT 格式
   - 处理行分割提高可读性
   - 加载现有字幕文件

### LangGraph 工作流

工具使用 LangGraph 管理复杂工作流：

- **转录工作流**：音频验证 → Whisper 处理 → 结果验证
- **翻译工作流**：输入验证 → 批量处理 → 翻译验证

## 配置

### 环境变量

| 变量 | 描述 | 默认值 |
|------|------|--------|
| `OPENAI_API_KEY` | 翻译所需API密钥 | 无 |
| `OPENAI_BASE_URL` | OpenAI兼容API的自定义基础URL | `https://api.openai.com/v1` |
| `OPENAI_MODEL` | 翻译用GPT模型 | `gpt-3.5-turbo` |
| `TRANSLATION_BATCH_SIZE` | 每批次处理的片段数 | `10` |

### 自定义API端点

工具支持OpenAI兼容API的自定义基础URL：

```bash
# 使用OpenAI兼容代理
export OPENAI_BASE_URL="https://api.openai-proxy.org/v1"

# 使用本地Ollama
export OPENAI_BASE_URL="http://localhost:11434/v1"

# 使用Azure OpenAI
export OPENAI_BASE_URL="https://your-resource.openai.azure.com/openai/deployments/your-deployment"
```

### Whisper 模型

可用模型尺寸：
- `tiny` - 最快，精度最低
- `base` - 良好平衡（默认）
- `small` - 更好精度
- `medium` - 高精度
- `large` - 最佳精度，较慢

### 最近更新

- **Python 3.9+**：从3.8+更新以支持最新包
- **UV包管理器**：现在使用现代UV而非pip
- **自定义基础URL**：支持OpenAI兼容API
- **最新依赖**：所有包更新到最新版本

## 故障排除

### 常见问题

1. **"未找到OpenAI API密钥"**
   - 确保`.env`文件存在且包含有效的`OPENAI_API_KEY`

2. **"未找到FFmpeg"**
   - 安装FFmpeg系统级或添加到PATH

3. **"CUDA内存不足"**
   - 使用较小的Whisper模型：`--model base`或`--model small`

4. **翻译质量问题**
   - 尝试不同的GPT模型：`--model gpt-4`（需要GPT-4访问权限）
   - 在`.env`中调整批量大小：`TRANSLATION_BATCH_SIZE=5`

### 性能提示

- 使用`--model base`进行更快处理
- 增加长视频的批量大小：`TRANSLATION_BATCH_SIZE=20`
- 使用SSD存储获得更好I/O性能

## 贡献

1. Fork 仓库
2. 创建功能分支
3. 进行更改
4. 如适用添加测试
5. 提交拉取请求

## 许可证

MIT 许可证 - 详见 LICENSE 文件

## 致谢

- [OpenAI Whisper](https://github.com/openai/whisper) - 转录
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - YouTube下载
- [LangGraph](https://github.com/langchain-ai/langgraph) - 工作流管理
- [LangChain](https://github.com/langchain-ai/langchain) - LLM集成