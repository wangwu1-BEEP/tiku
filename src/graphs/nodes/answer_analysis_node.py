"""
答案解析节点 - 生成标准答案和详细解析
"""
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage

from graphs.state import AnswerAnalysisInput, AnswerAnalysisOutput


def answer_analysis_node(
    state: AnswerAnalysisInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AnswerAnalysisOutput:
    """
    title: 答案解析
    desc: 为生成的题目提供标准答案和科学原理解析,符合小学五年级认知水平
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
    
    # 构建用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "question": state.question,
        "question_type": state.question_type,
        "options": state.options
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
        temperature=llm_config.get("temperature", 0.3),
        max_completion_tokens=llm_config.get("max_completion_tokens", 1024)
    )
    
    # 解析结果
    content = response.content if isinstance(response.content, str) else str(response.content)
    
    # 提取答案和解析
    lines = content.strip().split('\n')
    correct_answer = ""
    answer_analysis = ""
    
    for i, line in enumerate(lines):
        line = line.strip()
        if line.startswith('答案:') or line.startswith('正确答案:') or '【答案】' in line:
            correct_answer = line.replace('答案:', '').replace('正确答案:', '').replace('【答案】', '').strip()
        elif line.startswith('解析:') or line.startswith('答案解析:') or '【解析】' in line:
            # 提取解析内容(可能多行)
            analysis_lines = []
            for j in range(i+1, len(lines)):
                if lines[j].strip().startswith('答案:') or lines[j].strip().startswith('【'):
                    break
                analysis_lines.append(lines[j].strip())
            answer_analysis = '\n'.join(analysis_lines)
    
    # 如果没有提取到,使用整个内容
    if not correct_answer:
        correct_answer = "详见解析"
    if not answer_analysis:
        answer_analysis = content
    
    return AnswerAnalysisOutput(
        correct_answer=correct_answer,
        answer_analysis=answer_analysis
    )