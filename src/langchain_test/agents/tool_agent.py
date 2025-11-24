"""
ToolAgent 模块

使用 LangChain 官方的 create_agent 方式实现智能体
"""

from typing import List, Optional
from langchain_core.tools import Tool
from langchain.agents import create_agent
from langchain_core.callbacks import BaseCallbackHandler
import os
import inspect
import functools


class StepDisplayCallback(BaseCallbackHandler):
    """步骤显示回调处理器 - 实时显示工具调用步骤"""
    
    def on_tool_start(self, serialized, input_str, **kwargs):
        """工具开始调用时触发"""
        tool_name = serialized.get("name", "unknown")
        # 使用灰色ANSI码显示工具调用步骤
        print(f"\033[90m  🔧 调用 {tool_name}...\033[0m", flush=True)
    
    def on_tool_end(self, output, **kwargs):
        """工具调用结束时触发（可选）"""
        pass


class ToolAgent:
    """支持工具调用的 Agent 类，使用 LangChain 官方 create_agent"""
    
    def __init__(
        self,
        api_key: str,
        tools: List[Tool],
        model: str = "--",
        temperature: float = 0.7,
        max_tokens: int = 1024,
        system_message: Optional[str] = None,
        base_url: Optional[str] = None,
        manual_path: Optional[str] = None
    ):
        """
        初始化 ToolAgent
        
        Args:
            api_key: Anthropic API 密钥
            tools: 工具列表（Tool 对象）
            model: 使用的模型名称
            temperature: 温度参数
            max_tokens: 最大生成令牌数
            system_message: 系统提示词（可选）
            base_url: API Base URL（可选）
            manual_path: 业务手册文件路径（可选）
        """
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.base_url = base_url
        self.tools = tools
        
        # 读取业务手册或使用默认提示词
        if manual_path and os.path.exists(manual_path):
            try:
                with open(manual_path, 'r', encoding='utf-8') as f:
                    self.system_message = f.read()
                print(f"✓ 已加载业务手册: {manual_path}")
            except Exception as e:
                print(f"⚠ 加载业务手册失败: {e}，使用默认提示词")
                self.system_message = system_message or "你是一个有用的助手，可以使用工具来帮助用户。用中文回答问题。"
        else:
            self.system_message = system_message or "你是一个有用的助手，可以使用工具来帮助用户。用中文回答问题。"
        
        # 设置环境变量
        os.environ["ANTHROPIC_API_KEY"] = api_key
        if base_url:
            os.environ["ANTHROPIC_BASE_URL"] = base_url
        
        # 创建步骤显示回调处理器
        self.step_callback = StepDisplayCallback()
        
        # 使用官方的 create_agent 创建 agent（添加回调）
        try:
            # 将 Tool 对象转换为函数列表
            tool_functions = [tool.func for tool in tools]
            
            # 尝试使用回调参数
            self.agent = create_agent(
                model=model,
                tools=tool_functions,
                system_prompt=self.system_message,
                callbacks=[self.step_callback]
            )
        except TypeError:
            # 如果不支持callbacks参数，使用工具包装方式
            print("⚠ create_agent 不支持 callbacks，使用工具包装方式")
            self._wrap_tools_with_logger()
            
            # 重新获取包装后的工具函数
            tool_functions = [tool.func for tool in tools]
            
            self.agent = create_agent(
                model=model,
                tools=tool_functions,
                system_prompt=self.system_message
            )
    
    def _wrap_tools_with_logger(self):
        """包装工具函数，添加步骤显示（备用方案）"""
        for tool in self.tools:
            original_func = tool.func
            tool_name = tool.name
            
            def make_wrapper(name, func):
                @functools.wraps(func)
                def wrapped(*args, **kwargs):
                    # 调用前打印步骤（灰色）
                    print(f"\033[90m  🔧 调用 {name}...\033[0m", flush=True)
                    
                    # 使用inspect绑定参数
                    try:
                        sig = inspect.signature(func)
                        bound_args = sig.bind(*args, **kwargs)
                        bound_args.apply_defaults()
                        return func(*bound_args.args, **bound_args.kwargs)
                    except TypeError:
                        # 如果绑定失败，尝试直接调用
                        return func(*args, **kwargs)
                
                return wrapped
            
            tool.func = make_wrapper(tool_name, original_func)
    
    def chat_with_tools(self, message: str) -> str:
        """
        使用工具处理对话
        
        Args:
            message: 用户消息
            
        Returns:
            str: Agent 的响应内容
        """
        # 按照官方文档的方式调用
        result = self.agent.invoke({
            "messages": [
                {"role": "user", "content": message}
            ]
        })
        
        # 提取所有消息并构建完整响应
        if isinstance(result, dict) and "messages" in result:
            messages = result["messages"]
            response_parts = []
            
            for msg in messages:
                # 只处理工具消息（工具调用的返回结果）
                if hasattr(msg, 'type') and msg.type == 'tool':
                    if hasattr(msg, 'content') and msg.content:
                        # 确保内容是字符串
                        content = str(msg.content)
                        # 只添加非空内容（过滤掉 log_error 的空返回）
                        if content.strip():
                            response_parts.append(content)
            
            # 返回所有工具调用结果
            if response_parts:
                # 只返回最后一个工具调用的结果（通常是 forward 的结果）
                return response_parts[-1]
        
        return str(result)
    
    def add_tool(self, tool: Tool) -> None:
        """
        添加新工具
        
        Args:
            tool: Tool 对象
        """
        if tool not in self.tools:
            self.tools.append(tool)
            # 重新创建 agent
            tool_functions = [t.func for t in self.tools]
            self.agent = create_agent(
                model=self.model,
                tools=tool_functions,
                system_prompt=self.system_message
            )
    
    def remove_tool(self, tool_name: str) -> None:
        """
        移除工具
        
        Args:
            tool_name: 工具名称
        """
        self.tools = [t for t in self.tools if t.name != tool_name]
        # 重新创建 agent
        tool_functions = [t.func for t in self.tools]
        self.agent = create_agent(
            model=self.model,
            tools=tool_functions,
            system_prompt=self.system_message
        )
    
    def get_available_tools(self) -> List[str]:
        """
        获取可用工具列表
        
        Returns:
            List[str]: 工具名称列表
        """
        return [tool.name for tool in self.tools]
    
    def get_tool_descriptions(self) -> dict:
        """
        获取所有工具的描述
        
        Returns:
            dict: 工具名称到描述的映射
        """
        return {tool.name: tool.description for tool in self.tools}
    
    def __repr__(self) -> str:
        """返回 Agent 的字符串表示"""
        return (
            f"ToolAgent(model={self.model}, "
            f"temperature={self.temperature}, "
            f"max_tokens={self.max_tokens}, "
            f"tools={len(self.tools)})"
        )
