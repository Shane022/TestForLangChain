# 智能体业务手册系统

## 项目简介

这是一个基于 LangChain 和 Anthropic Claude 的智能客服系统，支持通过业务手册文件来定制智能体的行为规范。

## 功能特点

- ✅ 使用 LangChain 官方 `create_agent` 方法创建智能体
- ✅ 支持通过 Markdown 文件定制业务流程和话术规范
- ✅ 提供余额查询、提款、消息转发三个基础工具
- ✅ 交互式命令行界面

## 快速开始

### 1. 安装依赖

```bash
cd langchain_test
pip3 install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
ANTHROPIC_API_KEY=你的API密钥
ANTHROPIC_BASE_URL=https://api.anthropic.com  # 可选
DEFAULT_MODEL=claude-sonnet-4-5-20250929
```

### 3. 运行程序

```bash
python3 interactive_chat.py
```

## 业务手册使用

### 编辑业务手册

编辑 `business_manual.md` 文件来定制智能体的行为：

```markdown
# 智能体业务执行手册

## 角色定位
定义智能体的角色和职责

## 核心原则
1. 列出核心工作原则
2. 服务标准

## 业务流程
详细描述每个业务场景的处理流程

## 标准用语
定义各种场景下的标准话术

## 示例对话
提供具体的对话示例供 AI 学习
```

### 手册生效方式

修改 `business_manual.md` 后，重启程序即可生效。系统会在启动时自动加载手册内容。

## 工具说明

### 1. 余额工具（balance）
- **功能**：查询用户余额
- **调用**：当用户询问余额时自动调用
- **输出**：固定返回 "当前用户余额：200元"

### 2. 提款工具（withdraw）
- **功能**：执行提款操作
- **调用**：当用户提出提款需求时自动调用
- **输出**：固定返回 "提款操作成功"

### 3. 转发工具（forward）
- **功能**：转发消息
- **调用**：当用户需要转发消息时调用
- **输出**：返回 "转发消息：{消息内容}"

## 交互命令

在聊天界面中，支持以下命令：

- `tools` 或 `工具` - 查看可用工具列表
- `exit` 或 `quit` 或 `退出` - 退出程序

## 项目结构

```
langchain_test/
├── business_manual.md           # 业务手册文件
├── interactive_chat.py          # 主程序入口
├── requirements.txt             # 依赖列表
├── .env                        # 环境配置（需自行创建）
└── src/
    └── langchain_test/
        ├── config/             # 配置模块
        │   └── settings.py
        ├── agents/             # 智能体模块
        │   └── tool_agent.py
        └── tools/              # 工具模块
            └── custom_tools.py
```

## 自定义开发

### 添加新工具

1. 在 `src/langchain_test/tools/custom_tools.py` 中定义新工具函数
2. 创建对应的 Tool 对象
3. 在 `get_available_tools()` 中返回新工具

示例：

```python
def my_custom_tool(param: str) -> str:
    """自定义工具功能"""
    return f"处理结果：{param}"

def create_my_tool() -> Tool:
    return Tool(
        name="my_tool",
        description="工具描述",
        func=my_custom_tool
    )
```

### 修改业务规则

直接编辑 `business_manual.md` 文件即可，无需修改代码。

## 常见问题

### Q: 如何修改智能体的回复风格？
A: 编辑 `business_manual.md` 中的"标准用语"和"示例对话"部分。

### Q: 工具没有被调用怎么办？
A: 检查 `business_manual.md` 中是否明确说明了何时调用工具，以及调用的触发条件。

### Q: 如何使用不同的业务手册？
A: 在 `interactive_chat.py` 中修改 `manual_path` 参数指向不同的 .md 文件。

## 技术栈

- Python 3.x
- LangChain
- Anthropic Claude API
- python-dotenv

## 许可证

MIT License
