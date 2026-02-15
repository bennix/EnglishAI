#!/usr/bin/env python3
"""
测试听力练习集成（模拟 app.py 中的流程）
"""
from models import model_manager
from agents import ContentGenerator
import uuid

print("=" * 60)
print("🧪 测试听力练习音频合并集成")
print("=" * 60)
print()

# 初始化内容生成器
print("📝 初始化内容生成器...")
content_generator = ContentGenerator()
print()

# 模拟生成听力材料
print("🎧 模拟生成听力材料...")
print("-" * 60)

# 模拟 AI 返回的数据（结构化对话）
mock_material = {
    'dialogue': [
        "Li Ming: Excuse me, where is the nearest bookstore?",
        "Mary: Go straight and turn right at the traffic light.",
        "Li Ming: How long does it take to walk there?",
        "Mary: About ten minutes.",
        "Li Ming: Thank you very much!",
        "Mary: You're welcome. Have a nice day!"
    ],
    'questions': [
        {
            'question': 'Where does Li Ming want to go?',
            'options': [
                'A. The library',
                'B. The bookstore',
                'C. The supermarket',
                'D. The park'
            ],
            'answer': 'B'
        },
        {
            'question': 'How long does it take to walk there?',
            'options': [
                'A. 5 minutes',
                'B. 10 minutes',
                'C. 15 minutes',
                'D. 20 minutes'
            ],
            'answer': 'B'
        }
    ]
}

print("✅ 对话内容:")
for i, line in enumerate(mock_material['dialogue'], 1):
    print(f"  {i}. {line}")
print()

# 重置音色（新对话）
print("🔄 重置音色...")
model_manager.reset_speaker_voices()
print()

# 获取对话数据
dialogue_lines = mock_material.get('dialogue', [])

# 生成各句音频
print("🎵 生成各句音频...")
print("-" * 60)
audio_files = []
for i, line in enumerate(dialogue_lines, 1):
    print(f"\n{i}. 处理: {line}")
    audio_path = model_manager.text_to_speech(line)
    if audio_path:
        audio_files.append(audio_path)
        print(f"   ✓ 生成: {audio_path}")

print()
print(f"✅ 共生成 {len(audio_files)} 个音频文件")
print()

# 合并音频为完整对话
print("=" * 60)
print("🔗 合并音频为完整对话...")
print("=" * 60)
print()

merged_audio = None
if audio_files:
    merged_audio = model_manager.merge_dialogue_audio(
        audio_files,
        silence_duration=800,  # 每句之间停顿 0.8 秒
        output_filename=f"listening_{uuid.uuid4().hex[:8]}.mp3"
    )

print()
if merged_audio:
    print("=" * 60)
    print("✅ 听力练习集成测试完成！")
    print("=" * 60)
    print()
    print("📊 结果:")
    print(f"   对话句数: {len(dialogue_lines)}")
    print(f"   音频文件: {len(audio_files)}")
    print(f"   合并音频: static/{merged_audio}")
    print(f"   问题数量: {len(mock_material['questions'])}")
    print()
    print("🎧 播放方式:")
    print(f"   afplay static/{merged_audio}")
    print()
    print("💡 在应用中使用:")
    print("   1. 启动应用: ./start.sh")
    print("   2. 访问: http://localhost:5000/listening")
    print("   3. 点击「生成新题目」")
    print()
else:
    print("❌ 音频合并失败")
    print()
