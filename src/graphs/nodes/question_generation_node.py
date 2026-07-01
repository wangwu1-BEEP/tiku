"""
题目生成节点 - 根据科学知识点生成题目
"""
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage

from graphs.state import QuestionGenerationInput, QuestionGenerationOutput


def question_generation_node(
    state: QuestionGenerationInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> QuestionGenerationOutput:
    """
    title: 题目生成
    desc: 根据小学五年级科学知识点生成符合认知水平的题目,支持选择题、填空题、实验设计题等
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
        "question_type": state.question_type,
        "difficulty_ratio": state.difficulty_ratio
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
    
    # 简化解析:提取题目和选项
    lines = content.strip().split('\n')
    question_text = ""
    options = []
    
    for line in lines:
        line = line.strip()
        if line.startswith('题目:') or line.startswith('题:') or '【题目】' in line:
            question_text = line.replace('题目:', '').replace('题:', '').replace('【题目】', '').strip()
        elif line.startswith('选项:') or line.startswith('A.') or '【选项】' in line:
            # 提取选项
            if '选项:' in line or '【选项】' in line:
                continue
            if line.startswith('A.') or line.startswith('B.') or line.startswith('C.') or line.startswith('D.'):
                options.append(line)
    
    # 如果没有提取到,使用整个内容作为题目
    if not question_text:
        question_text = content
    
    return QuestionGenerationOutput(
        question=question_text,
        question_type=state.question_type,
        options=options
    )