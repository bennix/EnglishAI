#!/usr/bin/env python3
"""
测试音频合并功能
"""
from models import model_manager

print("=" * 60)
print("🎵 测试音频合并功能")
print("=" * 60)
print()

# 重置音色
model_manager.reset_speaker_voices()

# 生成对话
dialogue_texts = [
    "Li Ming: Excuse me, where is the library?",
    "Mary: Go straight and turn left at the second intersection.",
    "Li Ming: How far is it from here?",
    "Mary: About five minutes on foot.",
    "Li Ming: Thank you so much!",
    "Mary: You're welcome. Have a nice day!",
]

print("📝 生成对话音频...")
print("-" * 60)

# 生成各个音频文件
audio_files = []
for i, text in enumerate(dialogue_texts, 1):
    print(f"\n{i}. {text}")

    # 解析说话人
    speaker, actual_text = model_manager._parse_speaker_label(text)
    print(f"   说话人: {speaker}")
    print(f"   内容: {actual_text}")

    # 生成音频
    audio_path = model_manager.text_to_speech(text)
    audio_files.append(audio_path)
    print(f"   音频: {audio_path}")

print()
print("-" * 60)
print(f"✅ 生成了 {len(audio_files)} 个音频文件")
print()

# 合并音频
print("=" * 60)
print("🔗 合并音频文件...")
print("=" * 60)
print()

merged_audio = model_manager.merge_dialogue_audio(
    audio_files,
    silence_duration=800,  # 每句之间停顿 800ms
    output_filename="test_dialogue_merged.mp3"
)

print()
if merged_audio:
    print("=" * 60)
    print("✅ 测试完成！")
    print("=" * 60)
    print()
    print("📁 生成的文件:")
    print(f"   个人音频: static/{audio_files[0]} 等 ({len(audio_files)} 个)")
    print(f"   合并音频: static/{merged_audio}")
    print()
    print("🎧 播放方式:")
    print(f"   afplay static/{merged_audio}")
    print()
else:
    print("❌ 音频合并失败，请检查 pydub 是否已安装")
    print("   安装方法: pip install pydub")
    print("   macOS 还需要: brew install ffmpeg")
    print()
