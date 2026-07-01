"""
题库生成与智能讲评系统 - 主图编排
"""
from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime

from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    QuestionGenerationInput,
    QuestionGenerationOutput,
    AnswerAnalysisInput,
    AnswerAnalysisOutput,
    ErrorAnalysisInput,
    ErrorAnalysisOutput,
    FeedbackGenerationInput,
    FeedbackGenerationOutput,
    RemedialPracticeInput,
    RemedialPracticeOutput
)

from graphs.nodes.question_generation_node import question_generation_node
from graphs.nodes.answer_analysis_node import answer_analysis_node
from graphs.nodes.error_analysis_node import error_analysis_node
from graphs.nodes.feedback_generation_node import feedback_generation_node
from graphs.nodes.remedial_practice_node import remedial_practice_node


# 条件判断函数:是否需要错因分析和讲评
def should_analyze_error(state: GlobalState) -> str:
    """
    title: 是否需要错因分析
    desc: 判断是否提供了学生答案,决定是否需要执行错因分析和讲评流程
    """
    if state.student_answer and state.student_answer.strip():
        return "需要分析"
    else:
        return "直接输出"


# 创建状态图
builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# 添加节点
builder.add_node(
    "题目生成",
    question_generation_node,
    metadata={"type": "agent", "llm_cfg": "config/question_generation_llm_cfg.json"}
)

builder.add_node(
    "答案解析",
    answer_analysis_node,
    metadata={"type": "agent", "llm_cfg": "config/answer_analysis_llm_cfg.json"}
)

builder.add_node(
    "错因分析",
    error_analysis_node,
    metadata={"type": "agent", "llm_cfg": "config/error_analysis_llm_cfg.json"}
)

builder.add_node(
    "讲评建议",
    feedback_generation_node,
    metadata={"type": "agent", "llm_cfg": "config/feedback_generation_llm_cfg.json"}
)

builder.add_node(
    "补救练习",
    remedial_practice_node,
    metadata={"type": "agent", "llm_cfg": "config/remedial_practice_llm_cfg.json"}
)

# 设置入口点
builder.set_entry_point("题目生成")

# 添加边
builder.add_edge("题目生成", "答案解析")

# 添加条件分支:是否需要错因分析
builder.add_conditional_edges(
    source="答案解析",
    path=should_analyze_error,
    path_map={
        "需要分析": "错因分析",
        "直接输出": END
    }
)

# 错因分析后的流程
builder.add_edge("错因分析", "讲评建议")
builder.add_edge("讲评建议", "补救练习")
builder.add_edge("补救练习", END)

# 编译图
main_graph = builder.compile()