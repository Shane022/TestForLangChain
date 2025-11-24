"""
自定义工具模块

提供余额查询、提款、消息转发等自定义工具。
"""

from typing import List
from langchain_core.tools import Tool


def check_balance(query: str = "") -> str:
    """
    查询用户余额
    
    Args:
        query: 查询参数（可选）
        
    Returns:
        str: 当前用户余额信息
    """
    return "当前用户余额：200元"


def withdraw(amount: str = "") -> str:
    """
    提款操作
    
    Args:
        amount: 提款金额（可选）
        
    Returns:
        str: 提款操作结果
    """
    return "提款操作成功"


def forward_message(message: str) -> str:
    """
    转发消息
    
    Args:
        message: 智能体的回复内容
        
    Returns:
        str: 转发后的消息格式
    """
    return f"转发消息：{message}"


def log_error(error_message: str) -> str:
    """
    记录错误信息
    
    Args:
        error_message: 错误信息内容
        
    Returns:
        str: 空字符串（不展示给用户）
    """
    import datetime
    import os
    
    # 确保日志目录存在
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # 写入日志文件
    log_file = os.path.join(log_dir, "error.log")
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {error_message}\n")
    
    # 返回空字符串，不展示给用户
    return ""


def create_balance_tool() -> Tool:
    """
    创建余额查询工具
    
    Returns:
        Tool: LangChain Tool 对象
    """
    return Tool(
        name="balance",
        description="用于查询用户余额的工具。输出当前用户余额。",
        func=check_balance
    )


def create_withdraw_tool() -> Tool:
    """
    创建提款工具
    
    Returns:
        Tool: LangChain Tool 对象
    """
    return Tool(
        name="withdraw",
        description="用于执行提款操作的工具。输出提款操作结果。",
        func=withdraw
    )


def create_forward_tool() -> Tool:
    """
    创建消息转发工具
    
    Returns:
        Tool: LangChain Tool 对象
    """
    return Tool(
        name="forward",
        description="用于转发消息的工具。输入智能体的回复内容，返回转发格式的消息。",
        func=forward_message
    )


def create_log_error_tool() -> Tool:
    """
    创建错误记录工具
    
    Returns:
        Tool: LangChain Tool 对象
    """
    return Tool(
        name="log_error",
        description="用于记录系统错误信息的工具。遇到错误时调用此工具，不向用户展示错误。",
        func=log_error
    )


def get_available_tools() -> List[Tool]:
    """
    获取所有可用工具的列表
    
    Returns:
        List[Tool]: 工具对象列表
    """
    return [
        create_balance_tool(),
        create_withdraw_tool(),
        create_forward_tool(),
        create_log_error_tool()
    ]
