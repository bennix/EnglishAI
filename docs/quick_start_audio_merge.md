# 音频合并快速开始

## 📝 最简单的例子

```python
from models import model_manager

# 1. 准备对话文本
dialogue = [
    "Li Ming: Where is the library?",
    "Mary: Turn left at the corner.",
    "Li Ming: Thank you!",
]

# 2. 重置音色（新对话开始）
model_manager.reset_speaker_voices()

# 3. 生成各个音频
audio_files = []
for text in dialogue:
    audio = model_manager.text_to_speech(text)
    audio_files.append(audio)

# 4. 合并成一个文件
merged = model_manager.merge_dialogue_audio(
    audio_files,
    silence_duration=800,  # 每句之间停顿 0.8 秒
    output_filename="my_dialogue.mp3"
)

print(f"✅ 合并完成: static/{merged}")
```

## 🎯 运行测试

```bash
# 安装依赖（如果还没有）
pip install pydub

# 运行测试脚本
python test_audio_merge.py

# 播放合并后的音频
afplay static/audio/test_dialogue_merged.mp3
```

## 📚 完整文档

详细使用方法请参考: [audio_merge_guide.md](audio_merge_guide.md)

## 💡 使用场景

### 场景 1: 听力练习
```python
# 生成完整的听力材料，学生只需播放一个文件
exercise_audio = create_dialogue_and_merge(topic="shopping")
```

### 场景 2: Flask 应用
```python
@app.route('/listening')
def listening():
    # ... 生成对话 ...
    merged = model_manager.merge_dialogue_audio(audio_files)
    return render_template('listening.html', audio=merged)
```

### 场景 3: 批量生成教材
```python
# 为多个课程章节批量生成听力材料
for lesson in lessons:
    audio_files = generate_lesson_audio(lesson)
    merged = model_manager.merge_dialogue_audio(
        audio_files,
        output_filename=f"lesson_{lesson.id}.mp3"
    )
```

## ⚙️ 参数说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `audio_paths` | list | 必需 | 音频文件路径列表 |
| `silence_duration` | int | 500 | 句子间停顿（毫秒） |
| `output_filename` | str | 自动生成 | 输出文件名 |

**返回值:** 合并后的音频路径（如 `"audio/dialogue_xxx.mp3"`）

## 🔊 停顿时长建议

- **300-500ms** - 快速对话
- **500-800ms** - 正常对话（推荐）
- **800-1200ms** - 教学对话
- **1500ms+** - 留给学生思考时间

## ❓ 常见问题

**Q: 需要安装什么？**
A: `pip install pydub` + `brew install ffmpeg` (macOS)

**Q: 支持多少个音频？**
A: 无限制，但建议单个对话不超过 50 句

**Q: 音频质量会降低吗？**
A: 不会，使用 MP3 格式无损合并

**Q: 可以合并不同格式的音频吗？**
A: 可以，pydub 支持 MP3, WAV, OGG 等格式
