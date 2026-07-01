"""
题库生成与智能讲评系统 - 状态定义
"""
from typing import List, Dict, Optional, Any, Literal
from pydantic import BaseModel, Field


# ===== 全局状态 =====
class GlobalState(BaseModel):
    """全局状态定义"""
    # 基础信息
    topic: str = Field(default="", description="科学主题/知识点(如'热传导')")
    grade_level: str = Field(default="五年级", description="年级水平")
    difficulty_ratio: Dict[str, int] = Field(default={"基础": 5, "进阶": 3, "挑战": 2}, description="难度配比")
    
    # 题目相关
    question: str = Field(default="", description="生成的题目内容")
    question_type: str = Field(default="", description="题型(选择题/填空题/实验设计题等)")
    options: List[str] = Field(default=[], description="选择题选项")
    
    # 答案相关
    correct_answer: str = Field(default="", description="正确答案")
    answer_analysis: str = Field(default="", description="答案解析")
    
    # 学生答题情况(可选)
    student_answer: str = Field(default="", description="学生答案(用于错因分析)")
    error_type: str = Field(default="", description="错误类型分类")
    
    # 讲评相关
    gentle_feedback: str = Field(default="", description="温和引导型讲评内容")
    teacher_notes: str = Field(default="", description="给教师的教学建议")
    
    # 补救练习
    remedial_questions: List[str] = Field(default=[], description="变式练习题列表")


# ===== 图输入输出 =====
class GraphInput(BaseModel):
    """工作流输入"""
    topic: str = Field(..., description="科学主题/知识点")
    question_type: str = Field(default="选择题", description="题型偏好")
    difficulty_ratio: Dict[str, int] = Field(default={"基础": 5, "进阶": 3, "挑战": 2}, description="难度配比")
    student_answer: str = Field(default="", description="学生答案(可选,用于错因分析和讲评)")


class GraphOutput(BaseModel):
    """工作流输出"""
    question: str = Field(..., description="生成的题目")
    correct_answer: str = Field(..., description="正确答案")
    answer_analysis: str = Field(..., description="答案解析")
    gentle_feedback: str = Field(default="", description="温和引导型讲评")
    teacher_notes: str = Field(default="", description="教师教学建议")
    remedial_questions: List[str] = Field(default=[], description="变式练习题")


# ===== 各节点输入输出 =====

# 1. 题目生成节点
class QuestionGenerationInput(BaseModel):
    """题目生成节点输入"""
    topic: str = Field(..., description="科学主题")
    question_type: str = Field(default="选择题", description="题型")
    difficulty_ratio: Dict[str, int] = Field(default={"基础": 5, "进阶": 3, "挑战": 2}, description="难度配比")


class QuestionGenerationOutput(BaseModel):
    """题目生成节点输出"""
    question: str = Field(..., description="生成的题目内容")
    question_type: str = Field(..., description="题型")
    options: List[str] = Field(default=[], description="选项列表(选择题)")


# 2. 答案解析节点
class AnswerAnalysisInput(BaseModel):
    """答案解析节点输入"""
    question: str = Field(..., description="题目内容")
    question_type: str = Field(..., description="题型")
    options: List[str] = Field(default=[], description="选项列表")


class AnswerAnalysisOutput(BaseModel):
    """答案解析节点输出"""
    correct_answer: str = Field(..., description="正确答案")
    answer_analysis: str = Field(..., description="详细解析")


# 3. 错因分析节点
class ErrorAnalysisInput(BaseModel):
    """错因分析节点输入"""
    question: str = Field(..., description="题目")
    correct_answer: str = Field(..., description="正确答案")
    student_answer: str = Field(..., description="学生答案")


class ErrorAnalysisOutput(BaseModel):
    """错因分析节点输出"""
    error_type: str = Field(..., description="错误类型(概念性错误/变量控制失误/表述不规范/审题偏差)")
    error_description: str = Field(..., description="错误原因描述")


# 4. 讲评建议节点
class FeedbackGenerationInput(BaseModel):
    """讲评建议节点输入"""
    question: str = Field(..., description="题目")
    correct_answer: str = Field(..., description="正确答案")
    student_answer: str = Field(default="", description="学生答案")
    error_type: str = Field(default="", description="错误类型")
    error_description: str = Field(default="", description="错误描述")


class FeedbackGenerationOutput(BaseModel):
    """讲评建议节点输出"""
    gentle_feedback: str = Field(..., description="温和引导型讲评(儿童化语言)")
    teacher_notes: str = Field(..., description="给教师的教学建议")


# 5. 补救练习节点
class RemedialPracticeInput(BaseModel):
    """补救练习节点输入"""
    topic: str = Field(..., description="主题")
    question: str = Field(..., description="原题")
    error_type: str = Field(default="", description="错误类型")


class RemedialPracticeOutput(BaseModel):
    """补救练习节点输出"""
    remedial_questions: List[str] = Field(..., description="变式练习题列表(2-3题)")