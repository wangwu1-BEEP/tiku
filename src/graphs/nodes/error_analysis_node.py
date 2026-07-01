"""
错因分析节点 - 分析学生错误答案的原因
"""
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage

from graphs.state import ErrorAnalysisInput, ErrorAnalysisOutput


def error_analysis_node(
    state: ErrorAnalysisInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ErrorAnalysisOutput:
    """
    title: 错因分析
    desc: 分析学生错误答案的类型和原因,识别概念性错误、变量控制失误、表述不规范等问题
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
        "question": state.question,
        "correct_answer": state.correct_answer,
        "student_answer": state.student_answer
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
    
    # 提取错误类型和描述
    lines = content.strip().split('\n')
    error_type = ""
    error_description = ""
    
    for i, line in enumerate(lines):
        line = line.strip()
        if line.startswith('错误类型:') or '【错误类型】' in line:
            error_type = line.replace('错误类型:', '').replace('【错误类型】', '').strip()
        elif line.startswith('错误描述:') or line.startswith('原因:') or '【错误描述】' in line or '【原因】' in line:
            # 提取描述内容(可能多行)
            desc_lines = []
            for j in range(i+1, len(lines)):
                if lines[j].strip().startswith('错误类型:') or lines[j].strip().startswith('建议:') or lines[j].strip().startswith('【'):
                    break
                desc_lines.append(lines[j].strip())
            error_description = '\n'.join(desc_lines) if desc_lines else line
    
    # 默认值
    if not error_type:
        error_type = "概念性错误"
    if not error_description:
        error_description = content
    
    return ErrorAnalysisOutput(
        error_type=error_type,
        error_description=error_description
    )