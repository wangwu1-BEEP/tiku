"""
讲评建议节点 - 生成温和引导型讲评内容
"""
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage

from graphs.state import FeedbackGenerationInput, FeedbackGenerationOutput


def feedback_generation_node(
    state: FeedbackGenerationInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FeedbackGenerationOutput:
    """
    title: 讲评建议
    desc: 生成符合五年级认知水平的温和引导型讲评,使用儿童化、拟人化语言,搭建思维脚手架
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
        "student_answer": state.student_answer,
        "error_type": state.error_type,
        "error_description": state.error_description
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
        temperature=llm_config.get("temperature", 0.7),
        max_completion_tokens=llm_config.get("max_completion_tokens", 2048)
    )
    
    # 解析结果
    content = response.content if isinstance(response.content, str) else str(response.content)
    
    # 分离学生版讲评和教师建议
    lines = content.strip().split('\n')
    gentle_feedback = ""
    teacher_notes = ""
    
    feedback_lines = []
    notes_lines = []
    in_feedback = True
    
    for line in lines:
        line = line.strip()
        if '【给教师的建议】' in line or '教师建议:' in line or '给教师:' in line:
            in_feedback = False
            continue
        
        if in_feedback:
            feedback_lines.append(line)
        else:
            notes_lines.append(line)
    
    gentle_feedback = '\n'.join(feedback_lines)
    teacher_notes = '\n'.join(notes_lines)
    
    # 默认处理
    if not teacher_notes:
        teacher_notes = "建议使用实物演示帮助学生理解概念"
    
    return FeedbackGenerationOutput(
        gentle_feedback=gentle_feedback,
        teacher_notes=teacher_notes
    )