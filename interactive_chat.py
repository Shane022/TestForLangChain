"""
简单的交互式 Agent 聊天程序

使用 ToolAgent 实现终端交互式问答
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from langchain_test.config.settings import load_config
from langchain_test.agents.tool_agent import ToolAgent
from langchain_test.tools.custom_tools import get_available_tools


def main():
    """主函数 - 交互式聊天"""
    print("=" * 60)
    print("🤖 智能体交互式问答")
    print("=" * 60)
    
    try:
        # 加载配置
        config = load_config()
        print(f"✓ 配置加载成功")
        print(f"  模型: {config['model']}")
        
        # 获取工具
        tools = get_available_tools()
        print(f"✓ 已加载 {len(tools)} 个工具:")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}")
        
        # 创建 Agent（使用业务手册）
        agent = ToolAgent(
            api_key=config["api_key"],
            base_url=config.get("base_url"),
            tools=tools,
            model=config["model"],
            temperature=config["temperature"],
            max_tokens=config["max_tokens"],
            manual_path="business_manual.md"
        )
        print(f"✓ Agent 已创建\n")
        
        print("=" * 60)
        print("💡 使用说明:")
        print("  - 直接输入您的问题，按回车发送")
        print("  - 输入 'exit' 或 'quit' 退出程序")
        print("  - 输入 'tools' 查看可用工具")
        print("=" * 60)
        print()
        
        # 交互循环
        while True:
            # 获取用户输入
            try:
                user_input = input("👤 您: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n\n👋 再见！")
                break
            
            # 检查退出命令
            if user_input.lower() in ['exit', 'quit', '退出']:
                print("\n👋 再见！")
                break
            
            # 查看可用工具
            if user_input.lower() in ['tools', '工具']:
                print("\n" + "=" * 60)
                print("🛠️  可用工具:")
                print("=" * 60)
                for name, desc in agent.get_tool_descriptions().items():
                    print(f"\n📌 {name}")
                    print(f"   {desc}")
                print("\n" + "=" * 60 + "\n")
                continue
            
            # 如果输入为空，跳过
            if not user_input:
                continue
            
            # 发送消息给 Agent
            try:
                print(f"\n🤖 Agent:")
                response = agent.chat_with_tools(user_input)
                # 最终结果用白色显示
                print(f"\033[97m{response}\033[0m\n")
            except Exception as e:
                print(f"\n❌ 错误: {e}\n")
                import traceback
                traceback.print_exc()
    
    except ValueError as e:
        print(f"\n❌ 配置错误: {e}")
        print("\n请确保:")
        print("1. .env 文件存在")
        print("2. ANTHROPIC_API_KEY 已正确配置")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
