# 音频合并功能使用指南

将多个说话人的音频文件合并为一个完整的对话音频，用于听力练习。

---

## 🎯 功能说明

- **合并多段音频** - 将 A、B、C... 多人的音频按顺序合并
- **自动添加静音** - 每句话之间自动插入停顿（可配置）
- **保持音质** - 使用 MP3 格式，无损合并
- **简单易用** - 一个函数调用即可完成

---

## 📦 安装依赖

### 1. 安装 pydub

```bash
pip install pydub
```

### 2. 安装 ffmpeg（音频处理工具）

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg
```

**Windows:**
下载并安装: https://ffmpeg.org/download.html

---

## 🚀 基础用法

### 示例 1: 简单对话合并

```python
from models import model_manager

# 1. 重置音色（新对话）
model_manager.reset_speaker_voices()

# 2. 生成各个音频文件
audio_files = []

dialogue = [
    "Li Ming: Where is the library?",
    "Mary: Turn left at the corner.",
    "Li Ming: Thank you!",
]

for text in dialogue:
    audio_path = model_manager.text_to_speech(text)
    audio_files.append(audio_path)
    # audio_files = ["audio/xxx1.mp3", "audio/xxx2.mp3", ...]

# 3. 合并音频
merged_audio = model_manager.merge_dialogue_audio(audio_files)
# 返回: "audio/dialogue_xxxxx.mp3"
```

### 示例 2: 自定义停顿时长

```python
# 每句之间停顿 1 秒
merged_audio = model_manager.merge_dialogue_audio(
    audio_files,
    silence_duration=1000  # 毫秒
)
```

### 示例 3: 指定输出文件名

```python
merged_audio = model_manager.merge_dialogue_audio(
    audio_files,
    silence_duration=800,
    output_filename="lesson1_dialogue.mp3"
)
```

---

## 📋 API 参考

### `merge_dialogue_audio(audio_paths, silence_duration=500, output_filename=None)`

合并多个对话音频文件。

**参数:**

- `audio_paths` (list): 音频文件路径列表
  - 相对路径: `["audio/xxx.mp3", "audio/yyy.mp3"]`
  - 绝对路径: `["/path/to/audio1.mp3", ...]`

- `silence_duration` (int, 可选): 每句之间的静音时长（毫秒）
  - 默认: 500ms (0.5秒)
  - 推荐: 500-1000ms

- `output_filename` (str, 可选): 输出文件名
  - 默认: 自动生成 (如 `dialogue_abc123.mp3`)
  - 示例: `"lesson1.mp3"`

**返回:**

- `str`: 合并后的音频文件路径（相对于 `static/`）
- `None`: 合并失败时

**示例输出:**
```
🎵 正在合并 3 个音频文件...
   → 加载: audio_xxx1.mp3 (2500ms)
   → 加载: audio_xxx2.mp3 (3200ms)
   → 加载: audio_xxx3.mp3 (1800ms)
✅ 音频合并完成: dialogue_abc123.mp3
   总时长: 8.5秒
```

---

## 💡 实战示例

### 场景 1: 生成听力练习

```python
def create_listening_exercise(topic="daily conversation"):
    """创建完整的听力练习"""

    # 1. 重置音色
    model_manager.reset_speaker_voices()

    # 2. 对话脚本
    dialogue_script = [
        "Teacher: Good morning, class. Today we'll practice listening.",
        "Student A: Good morning, teacher!",
        "Student B: What will we listen to?",
        "Teacher: A conversation about shopping at a supermarket.",
        "Student A: That sounds interesting!",
    ]

    # 3. 生成各个音频
    audio_files = []
    dialogue_data = []

    for line in dialogue_script:
        # 生成音频
        audio_path = model_manager.text_to_speech(line)
        audio_files.append(audio_path)

        # 提取说话人和文本（用于显示）
        speaker, text = model_manager._parse_speaker_label(line)
        dialogue_data.append({
            'speaker': speaker,
            'text': text,
            'audio': audio_path  # 单独的音频（可选）
        })

    # 4. 合并成完整对话
    merged_audio = model_manager.merge_dialogue_audio(
        audio_files,
        silence_duration=800  # 每句停顿 0.8 秒
    )

    return {
        'dialogue': dialogue_data,
        'merged_audio': merged_audio,  # 完整对话音频
        'individual_audios': audio_files  # 各句单独音频
    }

# 使用
exercise = create_listening_exercise()
print(f"完整对话: {exercise['merged_audio']}")
print(f"句子数量: {len(exercise['dialogue'])}")
```

### 场景 2: Flask 路由集成

```python
from flask import render_template
from models import model_manager

@app.route('/listening', methods=['GET'])
def listening_exercise():
    # 重置音色
    model_manager.reset_speaker_voices()

    # 生成对话
    dialogue_texts = [
        "John: Have you seen my book?",
        "Sarah: Yes, it's on the table.",
        "John: Thanks! I've been looking for it.",
    ]

    # 生成音频
    audio_files = []
    dialogue_items = []

    for text in dialogue_texts:
        audio_path = model_manager.text_to_speech(text)
        audio_files.append(audio_path)

        speaker, content = model_manager._parse_speaker_label(text)
        dialogue_items.append({
            'speaker': speaker,
            'text': content
        })

    # 合并音频
    full_audio = model_manager.merge_dialogue_audio(audio_files)

    # 渲染模板
    return render_template(
        'listening.html',
        dialogue=dialogue_items,
        full_audio=full_audio  # 传递完整音频路径
    )
```

### 场景 3: 模板中播放

```html
<!-- templates/listening.html -->
<div class="listening-exercise">
    <h2>听力练习</h2>

    <!-- 完整对话播放器 -->
    <div class="audio-player">
        <h3>🎧 完整对话</h3>
        <audio controls>
            <source src="{{ url_for('static', filename=full_audio) }}" type="audio/mpeg">
        </audio>
    </div>

    <!-- 对话文本（供对照） -->
    <div class="dialogue-text">
        <h3>📝 对话内容</h3>
        {% for item in dialogue %}
        <p>
            <strong>{{ item.speaker }}:</strong> {{ item.text }}
        </p>
        {% endfor %}
    </div>
</div>
```

---

## ⚙️ 高级用法

### 1. 处理长对话（分段合并）

```python
def merge_long_dialogue(dialogue_texts, chunk_size=10):
    """分段处理长对话"""

    all_merged_files = []

    # 分成多个小段
    for i in range(0, len(dialogue_texts), chunk_size):
        chunk = dialogue_texts[i:i + chunk_size]

        # 生成音频
        audio_files = [model_manager.text_to_speech(t) for t in chunk]

        # 合并小段
        merged = model_manager.merge_dialogue_audio(
            audio_files,
            output_filename=f"part_{i // chunk_size + 1}.mp3"
        )
        all_merged_files.append(merged)

    # 再合并所有小段
    final_merged = model_manager.merge_dialogue_audio(
        all_merged_files,
        silence_duration=2000,  # 段落之间停顿 2 秒
        output_filename="full_dialogue.mp3"
    )

    return final_merged
```

### 2. 添加背景音乐

```python
from pydub import AudioSegment

def add_background_music(dialogue_audio, music_file, music_volume=-20):
    """为对话添加背景音乐"""

    # 加载对话和音乐
    dialogue = AudioSegment.from_mp3(f"static/{dialogue_audio}")
    music = AudioSegment.from_mp3(music_file)

    # 调整音乐音量
    music = music + music_volume  # 降低背景音乐音量（dB）

    # 循环背景音乐以匹配对话长度
    while len(music) < len(dialogue):
        music = music + music
    music = music[:len(dialogue)]  # 截取到对话长度

    # 混合对话和音乐
    mixed = dialogue.overlay(music)

    # 导出
    output_path = "static/audio/dialogue_with_music.mp3"
    mixed.export(output_path, format="mp3")

    return "audio/dialogue_with_music.mp3"
```

---

## 🔧 测试脚本

运行测试脚本验证功能：

```bash
python test_audio_merge.py
```

**预期输出:**
```
🎵 测试音频合并功能
📝 生成对话音频...
1. Li Ming: Excuse me, where is the library?
   说话人: Li Ming
   内容: Excuse me, where is the library?
   → 分配音色: Li Ming 👨 → en-US-GuyNeural
   音频: audio/xxx1.mp3

[... 更多对话 ...]

🔗 合并音频文件...
🎵 正在合并 6 个音频文件...
   → 加载: audio_xxx1.mp3 (3200ms)
   → 加载: audio_xxx2.mp3 (4100ms)
   [...]
✅ 音频合并完成: test_dialogue_merged.mp3
   总时长: 22.3秒

✅ 测试完成！
📁 生成的文件:
   个人音频: static/audio/xxx1.mp3 等 (6 个)
   合并音频: static/audio/test_dialogue_merged.mp3
```

---

## 📊 性能说明

| 操作 | 时间 | 说明 |
|------|------|------|
| 单句 TTS | ~2-3秒 | Edge TTS 生成单句 |
| 合并 10 句 | ~0.1秒 | 本地合并很快 |
| 合并 50 句 | ~0.5秒 | 几乎实时 |

---

## 🐛 故障排除

### Q1: `ModuleNotFoundError: No module named 'pydub'`

**A:** 安装 pydub:
```bash
pip install pydub
```

### Q2: `FileNotFoundError: [Errno 2] No such file or directory: 'ffprobe'`

**A:** 安装 ffmpeg:
```bash
# macOS
brew install ffmpeg

# Ubuntu
sudo apt-get install ffmpeg
```

### Q3: 合并后的音频有杂音或断裂

**A:** 可能是音频格式问题，确保所有输入文件都是有效的 MP3:
```python
# 检查音频文件
from pydub import AudioSegment
audio = AudioSegment.from_mp3("static/audio/xxx.mp3")
print(f"时长: {len(audio)}ms, 采样率: {audio.frame_rate}")
```

### Q4: 如何调整音量？

**A:** 使用 pydub 的音量调节:
```python
from pydub import AudioSegment

# 增加音量 10dB
audio = AudioSegment.from_mp3("input.mp3")
louder = audio + 10
louder.export("output.mp3", format="mp3")

# 减少音量
quieter = audio - 10
```

---

## 💡 最佳实践

1. **合理设置停顿时长**
   - 快速对话: 300-500ms
   - 正常对话: 500-800ms
   - 教学对话: 800-1200ms

2. **文件命名规范**
   ```python
   output_filename=f"lesson_{lesson_id}_dialogue.mp3"
   ```

3. **错误处理**
   ```python
   merged = model_manager.merge_dialogue_audio(audio_files)
   if merged is None:
       # 回退方案：使用第一个音频或报错
       merged = audio_files[0]
   ```

4. **清理临时文件**
   - 合并后可以删除单独的音频文件（如果不需要）
   - 使用 `_cleanup_old_audio_files()` 自动清理

---

## 🎯 完整工作流程

```python
# 1. 准备对话
dialogue_texts = [
    "A: ...",
    "B: ...",
    "A: ...",
]

# 2. 重置音色
model_manager.reset_speaker_voices()

# 3. 生成各个音频
audio_files = [
    model_manager.text_to_speech(text)
    for text in dialogue_texts
]

# 4. 合并音频
merged = model_manager.merge_dialogue_audio(
    audio_files,
    silence_duration=800,
    output_filename="my_dialogue.mp3"
)

# 5. 使用合并后的音频
print(f"完整对话: static/{merged}")
```

---

## 📚 相关文档

- [多人对话 TTS 使用指南](multi_speaker_tts_guide.md)
- [对话格式自动识别示例](dialogue_format_example.md)
- [TTS 问题排查指南](tts_troubleshooting.md)
