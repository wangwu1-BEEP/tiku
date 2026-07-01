# 项目概述
- **名称**: 题库生成与智能讲评系统
- **功能**: 小学五年级科学题库自动生成与温和引导型智能讲评,支持错因分析、个性化讲评和变式练习生成

## 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| 题目生成 | `nodes/question_generation_node.py` | agent | 根据科学知识点生成符合五年级认知水平的题目 | - | `config/question_generation_llm_cfg.json` |
| 答案解析 | `nodes/answer_analysis_node.py` | agent | 提供标准答案和儿童化解析 | - | `config/answer_analysis_llm_cfg.json` |
| 错因分析 | `nodes/error_analysis_node.py` | agent | 分析学生错误答案的类型和原因 | - | `config/error_analysis_llm_cfg.json` |
| 讲评建议 | `nodes/feedback_generation_node.py` | agent | 生成温和引导型讲评内容(儿童化语言) | - | `config/feedback_generation_llm_cfg.json` |
| 补救练习 | `nodes/remedial_practice_node.py` | agent | 生成针对性的变式练习题 | - | `config/remedial_practice_llm_cfg.json` |
| should_analyze_error | `graph.py` | condition | 判断是否需要错因分析和讲评 | 有学生答案→错因分析,无学生答案→END | - |

**类型说明**: task(task节点) / agent(大模型) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单
暂无子图

## 技能使用
- 所有节点均使用大语言模型(LLM)技能,基于`coze-coding-dev-sdk`的`LLMClient`
- 模型: `doubao-seed-1-8-251228`(支持多模态,适合生成儿童化内容)

## 工作流流程
1. **题目生成**: 根据输入的主题和题型生成题目
2. **答案解析**: 生成标准答案和详细解析
3. **条件判断**: 检查是否提供了学生答案
   - 有学生答案 → 进入错因分析流程
   - 无学生答案 → 直接输出结果
4. **错因分析**: 分析学生错误答案的类型和原因
5. **讲评建议**: 生成温和引导型讲评内容
6. **补救练习**: 生成变式练习题

## 输入输出
### 输入(GraphInput)
- `topic`: 科学主题/知识点(必填)
- `question_type`: 题型(可选,默认选择题)
- `difficulty_ratio`: 难度配比(可选)
- `student_answer`: 学生答案(可选,用于错因分析)

### 输出(GraphOutput)
- `question`: 生成的题目
- `correct_answer`: 正确答案
- `answer_analysis`: 答案解析
- `gentle_feedback`: 温和引导型讲评(可选)
- `teacher_notes`: 教师教学建议(可选)
- `remedial_questions`: 变式练习题列表(可选)

## 系统特色
- **认知适配**: 符合五年级学生认知水平,使用儿童化、拟人化语言
- **温和引导**: 采用"肯定亮点+关键疑问+启发提示"的三明治话术
- **精准诊断**: 四类错误类型分类(概念性错误/变量控制失误/表述不规范/审题偏差)
- **个性化补救**: 根据错因生成针对性变式练习

## 使用示例
```python
# 仅生成题目
input_data = {"topic": "热传导"}
result = main_graph.invoke(input_data)

# 生成题目+错因分析+讲评+补救练习
input_data = {
    "topic": "热传导",
    "student_answer": "A"
}
result = main_graph.invoke(input_data)
```