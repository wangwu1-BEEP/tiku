"""
补救练习节点 - 根据错因生成变式练习题
"""
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage

from graphs.state import RemedialPracticeInput, RemedialPracticeOutput


def remedial_practice_node(
    state: RemedialPracticeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> RemedialPracticeOutput:
    """
    title: 补救练习
    desc: 根据学生错误原因生成针对性的变式练习题,巩固知识点
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata']['llm_cfg'])
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "topic": state.topic,
        "question": state.question,
        "error_type": state.error_type
    })
    
    # 调用大模型
    client = LLMClient(ctx=ctx)
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.8),
        max_completion_tokens=llm_config.get("max_completion_tokens", 2048)
    )
    
    # 解析结果
    content = response.content if isinstance(response.content, str) else str(response.content)
    
    # 提取变式练习题
    remedial_questions = []
    lines = content.strip().split('\n')
    
    for i, line in enumerate(lines):
        line = line.strip()
        if line.startswith('变式练习1:') or line.startswith('练习1:') or '【变式练习1】' in line or '题目1:' in line:
            # 提取完整题目
            question_lines = []
            for j in range(i+1, min(i+5, len(lines))):
                next_line = lines[j].strip()
                if next_line.startswith('变式练习') or next_line.startswith('练习') or next_line.startswith('题目') or next_line.startswith('【'):
                    break
                question_lines.append(next_line)
            
            question_text = '\n'.join(question_lines)
            if question_text:
                remedial_questions.append(question_text)
    
    # 如果没有提取到题目,将整段内容按空行分割
    if not remedial_questions:
        # 简单分割
        parts = content.split('\n\n')
        for part in parts[:3]:  # 最多3题
            if part.strip():
                remedial_questions.append(part.strip())
    
    # 确保至少有题目
    if not remedial_questions:
        remedial_questions = ["请根据原题设计变式练习"]
    
    return RemedialPracticeOutput(
        remedial_questions=remedial_questions
    )