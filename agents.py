"""
AI Agent 类 - 封装三个不同功能的大模型
通过 Zenmux API 调用不同的模型
"""
import requests
import json
from config import Config

class BaseAgent:
    """AI Agent 基类"""

    def __init__(self, model_id):
        self.model_id = model_id
        self.api_key = Config.ZENMUX_API_KEY
        self.base_url = Config.ZENMUX_BASE_URL
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }

    def _call_api(self, messages, temperature=0.7, max_tokens=2000):
        """
        调用 Zenmux API

        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            temperature: 温度参数
            max_tokens: 最大 token 数

        Returns:
            str: 模型响应内容
        """
        try:
            print(f"   🤖 Calling API Model: {self.model_id}...")
            payload = {
                'model': self.model_id,
                'messages': messages,
                'temperature': temperature,
                'max_tokens': max_tokens
            }

            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=90  # 增加超时时间到 90 秒
            )

            response.raise_for_status()
            data = response.json()
            content = data['choices'][0]['message']['content']
            
            if not content:
                print(f"   ⚠️ Model {self.model_id} returned an empty response.")
                return {"error": "模型返回内容为空"}
                
            return content

        except requests.Timeout:
            return {"error": "模型响应超时，请重试"}
        except requests.RequestException as e:
            return {"error": f"API 调用失败: {str(e)}"}
        except (KeyError, IndexError) as e:
            return {"error": f"响应解析失败: {str(e)}"}

class ContentGenerator(BaseAgent):
    """
    内容生成 Agent
    使用 Kimi K2 Thinking Turbo (长上下文，高质量教学内容)
    """

    def __init__(self):
        super().__init__(Config.MODELS['content_generator'])
        print(f"   ✓ ContentGenerator ready ({self.model_id})")

    def generate_listening_material(self, topic=None):
        """
        生成听力材料

        Returns:
            dict: {
                'dialogue': "对话文本",
                'questions': [
                    {'question': '问题1', 'options': ['A', 'B', 'C', 'D'], 'answer': 'B'},
                    ...
                ]
            }
        """
        # 完整的中考听力话题库（涵盖学生日常生活和学习）
        topics = [
            # 日常交际
            '日常问候和介绍', '打电话约时间', '道歉和原谅', '感谢和回应',
            '邀请和接受/拒绝', '祝贺和祝愿', '请求帮助', '提供建议',

            # 学校生活
            '课堂学习讨论', '作业和考试', '学校社团活动', '图书馆借书',
            '体育课和运动', '学校食堂就餐', '班级活动策划', '师生交流',

            # 家庭生活
            '家务分工', '家庭聚餐', '周末计划', '生日聚会',
            '亲子沟通', '家庭旅行安排', '做饭和用餐', '整理房间',

            # 购物消费
            '超市购物', '服装店买衣服', '书店买书', '餐厅点餐',
            '讨价还价', '退换商品', '网上购物', '支付方式',

            # 健康医疗
            '看病就医', '药店买药', '健康饮食', '运动健身',
            '预防感冒', '牙医检查', '视力保护', '作息规律',

            # 出行交通
            '问路指路', '乘坐公交地铁', '打车出行', '火车站购票',
            '机场登机', '骑自行车', '交通安全', '导航使用',

            # 休闲娱乐
            '看电影', '听音乐会', '参观博物馆', '逛公园',
            '打篮球/踢足球', '游泳', '下棋', '看书',

            # 旅游度假
            '假期计划', '旅游景点参观', '预订酒店', '拍照留念',
            '旅游攻略讨论', '特产购买', '行程安排', '旅行分享',

            # 天气季节
            '天气预报', '季节变化', '气候讨论', '穿衣建议',
            '雨天出行', '夏日防晒', '冬季保暖', '春游秋游',

            # 兴趣爱好
            '绘画', '弹钢琴/吉他', '唱歌', '跳舞',
            '集邮', '摄影', '养宠物', '种花',

            # 节日庆祝
            '春节', '中秋节', '国庆节', '元旦',
            '生日', '教师节', '母亲节/父亲节', '儿童节',

            # 学习工具
            '使用字典', '上网查资料', '做笔记', '复习方法',
            '时间管理', '学习计划', '小组讨论', '课外阅读',

            # 社会实践
            '志愿者活动', '社区服务', '环保行动', '参观工厂',
            '职业体验', '义卖活动', '敬老院探访', '公益演出',

            # 科技数码
            '使用手机', '电脑学习', '网络安全', '科技产品',
            '社交媒体', '在线学习', '电子邮件', '视频通话',

            # 文化交流
            '中西文化对比', '传统习俗', '外国朋友交流', '语言学习',
            '文化节庆', '饮食文化', '礼仪礼节', '名胜古迹'
        ]

        topic = topic or f"主题：{topics[hash(str(hash)) % len(topics)]}"

        prompt = f"""
        生成一段适合中国初三学生的中考英语听力材料。

        要求：
        1. 两人对话，8-10句话
        2. {topic}
        3. 难度适中，包含常见高考词汇
        4. 生成3道听力理解题（单选题）
        5. 每道题必须包含 detailed explanation (解析)
        6. 对话格式：每句话必须以"说话人: 内容"的格式（如 "Li Ming: Hello!"）

        请以 JSON 格式返回：
        {{
            "dialogue": [
                "Li Ming: Hello, how are you?",
                "Mary: I'm fine, thank you!",
                ...
            ],
            "questions": [
                {{
                    "question": "问题内容",
                    "options": ["A. 选项A", "B. 选项B", "C. 选项C", "D. 选项D"],
                    "answer": "B",
                    "explanation": "解析内容..."
                }}
            ]
        }}

        注意：dialogue 必须是数组，每个元素是一句带说话人标记的对话（格式: "Name: content"）
        """

        messages = [{"role": "user", "content": prompt}]
        response = self._call_api(messages, temperature=0.8)

        if isinstance(response, dict) and 'error' in response:
            return response

        try:
            # 尝试解析 JSON
            # 有时模型会在 JSON 外包裹 markdown 代码块
            if '```json' in response:
                response = response.split('```json')[1].split('```')[0].strip()
            elif '```' in response:
                response = response.split('```')[1].split('```')[0].strip()

            result = json.loads(response)

            # 确保 dialogue 是数组格式
            if isinstance(result.get('dialogue'), str):
                # 如果是字符串，尝试按行分割
                result['dialogue'] = [
                    line.strip()
                    for line in result['dialogue'].split('\n')
                    if line.strip()
                ]

            return result
        except json.JSONDecodeError:
            return {
                'dialogue': [response] if isinstance(response, str) else [],
                'questions': []
            }

    def generate_reading_passage(self, topic=None):
        """
        生成阅读理解文章

        Returns:
            dict: {
                'passage': "文章内容",
                'title': "文章标题",
                'questions': [...]
            }
        """
        topics = ['科技发展', '环境保护', '文化交流', '教育改革', '健康生活']
        topic = topic or topics[hash(str(hash)) % len(topics)]

        prompt = f"""
        生成一篇适合中国中考的英语阅读理解文章。

        主题：{topic}
        字数：350-500词
        难度：中考强化/高一水平 (适合较长篇幅阅读)

        要求：
        1. 文章结构清晰（引入-多个细节展开-总结）
        2. 使用中考高频词汇并适当引入高一词汇，保证篇幅足够且内容丰富。
        3. 生成 5 道题目：3道单选 (Choice) + 2道简答 (Short Answer)
        4. 【重要】所有题目和选项必须使用英文 (Questions and options must be in English)。
        5. 每道题必须包含 detailed explanation (解析，中文)。

        【关键要求】
        1. 返回纯粹的 JSON 格式。
        2. 不要包含任何注释。
        3. 必须使用标准双引号。
        4. 切勿混合选择题和简答题的格式。

        返回 JSON 格式：
        {{
            "title": "文章标题",
            "passage": "文章正文...",
            "questions": [
                {{
                    "type": "choice", 
                    "question": "Question 1 (in English)?", 
                    "options": ["A. Option A", "B. Option B", "C. Option C", "D. Option D"], 
                    "answer": "B", 
                    "explanation": "解析..."
                }},
                {{
                    "type": "short_answer", 
                    "question": "Question 4 (in English)?", 
                    "sample_answer": "Reference answer...", 
                    "explanation": "解析..."
                }}
            ]
        }}
        """

        messages = [{"role": "user", "content": prompt}]
        # 增加思考时间，减少温度
        response = self._call_api(messages, temperature=0.3, max_tokens=4000)

        if isinstance(response, dict) and 'error' in response:
            return response

        print(f"\n📚 DEBUG RAW READING RESPONSE:\n{response}\n")

        try:
            # 1. 尝试提取 JSON 代码块
            import re
            json_block = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
            if json_block:
                response = json_block.group(1)
            else:
                # 2. 尝试提取首尾大括号之间的内容
                json_match = re.search(r'\{.*\}', response, re.DOTALL)
                if json_match:
                    response = json_match.group(0)

            # 3. 清理常见的 JSON 错误
            response = re.sub(r',\s*([\]}])', r'\1', response) # 移除尾随逗号

            data = json.loads(response)
            
            # 安全性检查
            if 'passage' not in data or 'questions' not in data:
                raise ValueError("JSON missing required fields")
                
            return data
            
        except Exception as e:
            print(f"❌ 阅读生成失败: {e}")
            return {
                'title': '生成失败',
                'passage': f"Content generation failed (Parsing error). Please try generating again.\n\nRaw response preview: {str(response)[:200]}...",
                'questions': [],
                'error': str(e)
            }

    def generate_writing_topic(self):
        """
        生成作文题目
        
        Returns:
            dict: {
                'title': "题目",
                'instruction': "详细要求",
                'category': "类别"
            }
        """
        categories = [
            'School Life (校园生活)', 
            'Personal Growth (个人成长)', 
            'Social Issues (社会热点)', 
            'Traditional Culture (传统文化)', 
            'Interpersonal Relationships (人际关系)', 
            'Technology & Future (科技与未来)',
            'Environmental Protection (环境保护)',
            'Health & Safety (健康与安全)'
        ]
        import random
        category = random.choice(categories)
        
        prompt = f"""
        生成一个适合中国初三学生的中考英语作文题目。
        
        类别：{category}
        
        要求：
        1. 题目新颖，贴近学生生活
        2. 包含明确的写作要求（3-4点提纲）
        3. 难度适中（80-100词）
        
        返回 JSON 格式：
        {{
            "title": "作文标题",
            "instruction": "详细的写作要求和提示（中文）...",
            "category": "{category}"
        }}
        """
        
        messages = [{"role": "user", "content": prompt}]
        response = self._call_api(messages, temperature=0.8)
        
        if isinstance(response, dict) and 'error' in response:
            return {
                'title': 'My School Life',
                'instruction': '请写一篇关于你学校生活的短文。内容包括：1. 你的学校是什么样的 2. 你最喜欢的科目 3. 你对学校的感受。字数：80-100词。',
                'category': 'School Life'
            }
            
        try:
            import re
            match = re.search(r'```(?:json)?\s*(.*?)```', response, re.DOTALL)
            if match:
                response = match.group(1)
            elif '{' in response and '}' in response:
                response = response[response.find('{'):response.rfind('}')+1]

            return json.loads(response)
        except json.JSONDecodeError:
            return {
                'title': f'Writing about {category}',
                'instruction': response,
                'category': category
            }

class Evaluator(BaseAgent):
    """
    评估批改 Agent
    使用 Claude Opus 4.5 (强大推理能力，适合主观题批改)
    """

    def __init__(self):
        super().__init__(Config.MODELS['evaluator'])
        print(f"   ✓ Evaluator ready ({self.model_id})")

    def evaluate_writing(self, essay, prompt_text):
        """
        批改作文

        Returns:
            dict: {
                'score': 18,  # 总分 20
                'content': {'score': 5, 'feedback': '...'},
                'structure': {'score': 4, 'feedback': '...'},
                'grammar': {'score': 5, 'feedback': '...'},
                'vocabulary': {'score': 4, 'feedback': '...'},
                'suggestions': [...]
            }
        """
        # 强化提示词：禁止包含注释
        prompt = f"""
        你是一位资深的英语教师，正在批改中考英语作文。

        作文题目：{prompt_text}

        学生作文：
        {essay}

        请根据中考评分标准（总分20分）进行评分。
        
        【重要】必须严格检查作文是否符合题目要求（Task Fulfillment）：
        1. 是否覆盖了题目中的所有要点？
        2. 是否偏题或离题？
        3. 字数是否符合要求？

        【关键要求】
        1. 返回纯粹的 JSON 格式。
        2. 不要包含任何注释（如 // 或 #）。
        3. 必须使用标准双引号。
        4. 不要使用单引号包裹键或值。
        5. 【特别注意】JSON 字符串内部的双引号必须转义（例如： "He said \"Hello\""），否则会导致解析失败。

        请返回 JSON 格式结果：
        {{
            "total_score": 18,
            "task_fulfillment": {{ "score": 5, "feedback": "点评是否切题以及要点覆盖情况" }},
            "content": {{ "score": 4, "feedback": "内容反馈" }},
            "structure": {{ "score": 4, "feedback": "结构反馈" }},
            "grammar": {{ "score": 5, "feedback": "语法反馈" }},
            "vocabulary": {{ "score": 4, "feedback": "词汇反馈" }},
            "suggestions": ["改进建议1", "改进建议2"],
            "corrected_errors": [
                {{ "original": "错句", "corrected": "改正后的句子", "explanation": "错误原因" }}
            ]
        }}
        """

        messages = [{"role": "user", "content": prompt}]
        response = self._call_api(messages, temperature=0.3, max_tokens=2000)

        if isinstance(response, dict) and 'error' in response:
            return response

        print(f"\n📝 DEBUG RAW RESPONSE:\n{response}\n")

        try:
            # 1. 尝试提取 JSON 代码块
            import re
            json_block = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
            if json_block:
                response = json_block.group(1)
            else:
                # 2. 尝试提取首尾大括号之间的内容
                json_match = re.search(r'\{.*\}', response, re.DOTALL)
                if json_match:
                    response = json_match.group(0)

            # 3. 清理常见的 JSON 错误
            # 移除 JS 风格的注释 // ...
            response = re.sub(r'//.*', '', response)
            # 移除数组或对象最后一个元素后的逗号
            response = re.sub(r',\s*([\]}])', r'\1', response)

            result = json.loads(response)
            
            # 确保关键字段存在
            required_fields = ['content', 'structure', 'grammar', 'vocabulary']
            for field in required_fields:
                if field not in result or not isinstance(result[field], dict):
                    result[field] = {'score': 3, 'feedback': '未提供详细评分'}
            
            if 'total_score' not in result:
                result['total_score'] = sum([result[f]['score'] for f in required_fields])

            if 'suggestions' not in result:
                result['suggestions'] = ["请参考范文进行修改。"]
            
            # 确保 task_fulfillment 存在 (虽然不是 calculate total score的一部分，但模板需要)
            if 'task_fulfillment' not in result:
                 result['task_fulfillment'] = {'score': 3, 'feedback': '未提供详细评分'}
                
            return result
        except Exception as e:
            print(f"❌ 评分解析失败: {e}")
            return {
                'total_score': 12,
                'task_fulfillment': {'score': 3, 'feedback': '评分解析失败，请重试。'},
                'content': {'score': 3, 'feedback': '评分解析失败，请重试。'},
                'structure': {'score': 3, 'feedback': '评分解析失败，请重试。'},
                'grammar': {'score': 3, 'feedback': '评分解析失败，请重试。'},
                'vocabulary': {'score': 3, 'feedback': '评分解析失败，请重试。'},
                'suggestions': ["系统暂时无法评分，请稍后再试。"],
                'corrected_errors': []
            }

    def evaluate_speaking(self, transcript, topic):
        """
        评估口语转录文本

        Returns:
            dict: {
                'fluency': 7,  # 流利度 /10
                'grammar': 6,  # 语法 /10
                'vocabulary': 7,  # 词汇 /10
                'content': 8,  # 内容 /10
                'total_score': 28,  # 总分 /40
                'feedback': '...'
            }
        """
        prompt = f"""
        你是英语口语测评专家，正在评估初三学生的口语表现。

        题目：{topic}

        学生转录文本：
        {transcript}

        请评估以下四个维度（每项10分）：
        1. 流利度：语言流畅性，停顿次数
        2. 语法：语法准确性，时态使用
        3. 词汇：词汇丰富度和准确性
        4. 内容：内容完整性，切题程度

        返回 JSON：
        {{
            "fluency": 7,
            "grammar": 6,
            "vocabulary": 7,
            "content": 8,
            "total_score": 28,
            "feedback": "整体评价...",
            "suggestions": ["改进建议1", "建议2"]
        }}
        """

        messages = [{"role": "user", "content": prompt}]
        response = self._call_api(messages, temperature=0.3)

        if isinstance(response, dict) and 'error' in response:
            return response

        try:
            if '```json' in response:
                response = response.split('```json')[1].split('```')[0].strip()
            elif '```' in response:
                response = response.split('```')[1].split('```')[0].strip()

            return json.loads(response)
        except json.JSONDecodeError:
            return {'error': '评分解析失败', 'raw': response}

    def check_answers(self, questions, user_answers):
        """
        批改客观题和主观题 (混合评分模式)
        """
        details = []
        total_score = 0
        actual_score = 0
        subjective_questions = []

        # 1. 第一轮：本地评分单选题，识别主观题
        for i in range(len(questions)):
            q = questions[i]
            user_ans = user_answers[i] if i < len(user_answers) else ""
            q_type = q.get('type', 'choice')
            q_score = q.get('score', 10)
            total_score += q_score

            if q_type == 'choice' and q.get('answer'):
                # 单选题：本地比对
                correct_ans = str(q.get('answer')).strip()[0].upper() if q.get('answer') else ""
                user_clean_ans = str(user_ans).strip()[0].upper() if user_ans else ""
                
                is_correct = user_clean_ans == correct_ans
                if is_correct:
                    actual_score += q_score
                
                details.append({
                    "question_index": i,
                    "correct": is_correct,
                    "user_answer": user_ans,
                    "correct_answer": q.get('answer'),
                    "explanation": q.get('explanation', '根据文章内容，该选项最符合题意。')
                })
            else:
                # 主观题 或 缺失标准答案：放入 AI 处理队列
                subjective_questions.append({
                    "index": i,
                    "question": q,
                    "user_answer": user_ans
                })

        # 2. 第二轮：如果有主观题，调用 AI 评分
        if subjective_questions:
            print(f"   🤖 Calling AI ({self.model_id}) to grade {len(subjective_questions)} subjective questions...")
            
            prompt = f"""
            你是一位资深的英语教师，请对以下英语阅读题的【简答题/主观题】进行批改评分。

            题目与标准答案：
            {[sq['question'] for sq in subjective_questions]}

            学生答案：
            {[sq['user_answer'] for sq in subjective_questions]}

            要求：
            1. 根据标准答案 (sample_answer) 判定学生回答是否意思准确。
            2. 给出一个 0-10 的分数。
            3. 提供详细的中文解析 (explanation)。
            4. 必须严格遵守 JSON 格式，不要包含注释。

            返回 JSON 格式：
            {{
                "results": [
                    {{
                        "score": 8,
                        "correct": true,
                        "explanation": "解析内容..."
                    }}
                ]
            }}
            """
            
            messages = [{"role": "user", "content": prompt}]
            response = self._call_api(messages, temperature=0.3)
            
            try:
                # 解析 AI 响应
                if '```json' in response:
                    response = response.split('```json')[1].split('```')[0].strip()
                elif '```' in response:
                    response = response.split('```')[1].split('```')[0].strip()
                elif '{' in response and '}' in response:
                    response = response[response.find('{'):response.rfind('}')+1]

                ai_data = json.loads(response)
                ai_results = ai_data.get('results', [])

                for idx, sq in enumerate(subjective_questions):
                    original_idx = sq['index']
                    q = sq['question']
                    
                    if idx < len(ai_results):
                        ai_res = ai_results[idx]
                        score = ai_res.get('score', 0)
                        actual_score += score
                        
                        details.append({
                            "question_index": original_idx,
                            "correct": ai_res.get('correct', score >= 6),
                            "user_answer": sq['user_answer'],
                            "correct_answer": q.get('sample_answer') or q.get('answer'),
                            "explanation": ai_res.get('explanation', q.get('explanation', 'AI 暂未提供解析'))
                        })
                    else:
                        # 兜底：如果 AI 返回的数量不足
                        details.append({
                            "question_index": original_idx,
                            "correct": False,
                            "user_answer": sq['user_answer'],
                            "correct_answer": q.get('sample_answer') or q.get('answer'),
                            "explanation": "批改服务暂时不可用。"
                        })

            except Exception as e:
                print(f"❌ AI 批改解析失败: {e}")
                for sq in subjective_questions:
                    details.append({
                        "question_index": sq['index'],
                        "correct": False,
                        "user_answer": sq['user_answer'],
                        "correct_answer": sq['question'].get('sample_answer'),
                        "explanation": f"批改解析出错，参考答案：{sq['question'].get('sample_answer')}"
                    })

        # 3. 排序详情，确保顺序与题目一致
        details.sort(key=lambda x: x['question_index'])

        return {
            "score": actual_score,
            "total": total_score,
            "details": details
        }

class QuestionGenerator(BaseAgent):
    """
    题目生成 Agent
    使用 MiniMax M2.1 (逻辑严密，结构化出题)
    """

    def __init__(self):
        super().__init__(Config.MODELS['question_generator'])
        print(f"   ✓ QuestionGenerator ready ({self.model_id})")

    def generate_multiple_choice(self, passage, count=3):
        """
        基于文章生成单选题
        """
        if not passage or "failed" in passage.lower() or len(passage) < 50:
            print("   ⚠️ Skipping extra question generation: Invalid or error passage.")
            return []

        prompt = f"""
        基于以下内容生成 {count} 道中考难度的单选题。

        内容：
        {passage}

        要求：
        1. 【重要】题目和选项必须全部使用英文 (Questions and options must be in English)。
        2. 题目类型多样（细节题、推理题、词义题）
        3. 干扰项设计合理
        4. 每题都要包含详细解析 (Explain in Chinese)

        返回 JSON 数组格式：
        [
            {{
                "question": "Question content (in English)?",
                "options": ["A. Option A", "B. Option B", "C. Option C", "D. Option D"],
                "answer": "C",
                "explanation": "解析..."
            }}
        ]
        """

        messages = [{"role": "user", "content": prompt}]
        response = self._call_api(messages, temperature=0.6)

        if isinstance(response, dict) and 'error' in response:
            return []

        try:
            # 1. 尝试提取 JSON 代码块
            import re
            json_block = re.search(r'```(?:json)?\s*(\[.*?\])\s*```', response, re.DOTALL)
            if json_block:
                response = json_block.group(1)
            else:
                # 2. 尝试提取首尾方括号之间的内容
                json_match = re.search(r'\[.*\]', response, re.DOTALL)
                if json_match:
                    response = json_match.group(0)

            # 3. 清理常见的 JSON 错误
            response = re.sub(r',\s*([\]}])', r'\1', response) # 移除尾随逗号

            return json.loads(response)
        except json.JSONDecodeError:
            print(f"❌ 额外题目解析失败: {response[:100]}...")
            return []

# 初始化全局 Agents
def init_agents():
    """初始化所有 Agents"""
    print("\n🔗 正在初始化 AI Agents...")
    try:
        content_gen = ContentGenerator()
        evaluator = Evaluator()
        question_gen = QuestionGenerator()
        print("✅ 所有 Agents 已就绪\n")
        return content_gen, evaluator, question_gen
    except Exception as e:
        print(f"❌ Agents 初始化失败: {e}")
        return None, None, None
