# 智能软件研发协作系统

## 项目简介

这是一个基于Microsoft AutoGen和Streamlit构建的智能软件研发协作系统，通过三个专用智能体协作完成软件开发任务：

- **Designer (设计师)**：负责将用户需求转化为技术架构，输出Mermaid流程图
- **Critic (批判者)**：负责审查设计和代码，提出具体修改意见，拥有"一票否决权"
- **Coder (工程师)**：负责编写Python代码并运行测试，根据Critic的意见进行迭代

## 技术栈

- **语言**：Python 3.10+
- **框架**：Microsoft AutoGen (0.2.27)
- **UI**：Streamlit (1.36.0)
- **可视化**：st.mermaid for rendering charts
- **执行**：Safe local execution for generated code (with user confirmation)

## 安装说明

1. **克隆项目**：
   ```bash
   git clone <repository-url>
   cd smart-dev-team
   ```

2. **创建虚拟环境**：
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **安装依赖**：
   ```bash
   pip install -r requirements.txt
   ```

## 运行说明

1. **启动应用**：
   ```bash
   streamlit run app.py
   ```

2. **使用流程**：
   - 在左侧边栏输入您的OpenAI API Key
   - 选择合适的模型（推荐使用gpt-4）
   - 在顶部输入框中描述您的软件需求
   - 点击"开始研发"按钮
   - 系统会自动启动智能体协作流程
   - 查看对话日志、技术架构图和生成的代码
   - 点击"确认运行代码"按钮执行生成的代码

## 项目结构

```
smart-dev-team/
├── requirements.txt    # 依赖项
├── agents_config.py    # 智能体配置
├── workflow.py         # 工作流管理
├── app.py              # Streamlit前端
└── README.md           # 说明文档
```

## 注意事项

1. **API Key**：需要有效的OpenAI API Key才能运行
2. **模型选择**：不同模型的性能和成本不同，请根据需要选择
3. **代码安全**：生成的代码在运行前会显示并需要用户确认，确保安全性
4. **运行时间**：复杂任务可能需要较长时间，请耐心等待
5. **错误处理**：如果遇到JSON解析错误，系统会自动要求智能体重试

## 示例需求

```
设计一个简单的计算器应用，支持加减乘除运算，具有良好的用户界面和错误处理
```

## 系统特点

- **多智能体协作**：通过GroupChat模式管理智能体对话
- **JSON格式输出**：所有智能体输出均为JSON格式，确保程序可解析
- **实时流式显示**：前端实时展示智能体的思考过程
- **可视化架构**：动态渲染Mermaid架构图
- **代码安全**：用户确认后才执行生成的代码
- **可扩展性**：易于添加新的智能体或功能
