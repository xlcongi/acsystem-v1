# 智能软件研发协作系统 - Streamlit前端
import streamlit as st
api_key = st.secrets["openai"]["api_key"]
client = openai.OpenAI(api_key=api_key)

import streamlit as st
import json
import os
from workflow import WorkflowManager

# 设置页面配置
st.set_page_config(
    page_title="智能软件研发协作系统",
    page_icon="🤖",
    layout="wide",
)

# 页面标题
st.title("智能软件研发协作系统")

# 左侧边栏 - 配置
with st.sidebar:
    st.header("系统配置")
    
    # API Key配置
    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="请输入您的OpenAI API Key",
        value=os.environ.get("OPENAI_API_KEY", ""),
    )
    
    # 模型选择
    model = st.selectbox(
        "模型选择",
        ["gpt-4", "gpt-3.5-turbo", "gpt-4o"],
        index=0,
    )
    
    # 系统状态
    st.header("系统状态")
    if "workflow" not in st.session_state:
        st.session_state.workflow = None
        st.session_state.messages = []
        st.session_state.mermaid = ""
        st.session_state.code = ""
        st.session_state.test_result = ""
        st.session_state.running = False
    
    # 重置按钮
    if st.button("重置系统"):
        st.session_state.workflow = None
        st.session_state.messages = []
        st.session_state.mermaid = ""
        st.session_state.code = ""
        st.session_state.test_result = ""
        st.session_state.running = False
        st.rerun()

# 主区域 - 顶部：用户输入
st.header("用户需求")
user_input = st.text_area(
    "请输入您的软件需求",
    placeholder="例如：设计一个简单的计算器应用，支持加减乘除运算",
    height=100,
)

# 运行按钮
run_button = st.button(
    "开始研发",
    disabled=not api_key or not user_input or st.session_state.running,
)

# 主区域 - 中部：三列布局
col1, col2, col3 = st.columns(3)

# 第一列：对话日志
with col1:
    st.header("对话日志")
    chat_container = st.container()
    
    # 显示对话消息
    for msg in st.session_state.messages:
        with chat_container.chat_message(msg["role"]):
            st.markdown(msg["content"])

# 第二列：Mermaid实时渲染图
with col2:
    st.header("技术架构图")
    if st.session_state.mermaid:
        st.mermaid(st.session_state.mermaid)
    else:
        st.info("等待设计师生成架构图...")

# 第三列：代码展示
with col3:
    st.header("代码展示")
    if st.session_state.code:
        st.code(st.session_state.code, language="python")
        
        # 测试结果
        if st.session_state.test_result:
            st.subheader("测试结果")
            st.success(st.session_state.test_result)
        
        # 运行代码按钮
        if st.button("确认运行代码"):
            # 这里可以添加代码运行逻辑
            st.info("代码运行中...")
    else:
        st.info("等待工程师编写代码...")

# 底部：运行状态
st.header("运行状态")
status_container = st.empty()

# 流式回调函数
def stream_callback(text):
    """处理流式输出"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # 简单处理，实际应用中可能需要更复杂的逻辑
    st.session_state.messages.append({
        "role": "assistant",
        "content": text,
    })
    
    # 更新对话日志
    with chat_container:
        with st.chat_message("assistant"):
            st.markdown(text)
    
    # 尝试解析JSON
    try:
        # 提取JSON部分
        if "```json" in text:
            json_str = text.split("```json")[1].split("```")[0].strip()
        else:
            json_str = text.strip()
        
        data = json.loads(json_str)
        
        # 更新Mermaid图
        if data.get("type") == "design":
            st.session_state.mermaid = data.get("mermaid", "")
        # 更新代码
        elif data.get("type") == "coder":
            st.session_state.code = data.get("code", "")
            st.session_state.test_result = data.get("test_result", "")
        
        # 重新渲染页面
        st.rerun()
    except:
        pass

# 处理运行按钮点击
if run_button:
    # 检查API Key
    if not api_key:
        st.error("请输入OpenAI API Key")
    else:
        # 设置运行状态
        st.session_state.running = True
        status_container.info("系统正在运行中...")
        
        # 初始化工作流管理器
        if st.session_state.workflow is None:
            st.session_state.workflow = WorkflowManager(api_key, model)
            st.session_state.workflow.set_stream_callback(stream_callback)
        
        # 运行工作流
        try:
            # 清空之前的消息
            st.session_state.messages = []
            st.session_state.messages.append({
                "role": "user",
                "content": user_input,
            })
            
            # 显示用户输入
            with chat_container:
                with st.chat_message("user"):
                    st.markdown(user_input)
            
            # 运行工作流
            result = st.session_state.workflow.run(user_input)
            
            # 更新状态
            st.session_state.mermaid = result["mermaid"]
            st.session_state.code = result["code"]
            st.session_state.test_result = result["test_result"]
            
            # 完成状态
            status_container.success("研发任务完成！")
        except Exception as e:
            status_container.error(f"运行失败: {str(e)}")
        finally:
            st.session_state.running = False

# 显示系统提示
st.markdown("""
---
### 系统说明
- **Designer**：负责将用户需求转化为技术架构，输出Mermaid流程图
- **Critic**：负责审查设计和代码，拥有"一票否决权"
- **Coder**：负责编写Python代码并运行测试
- 所有智能体输出均为JSON格式，确保程序可解析
- 代码运行前需要用户确认，确保安全性
""")
