# 智能软件研发协作系统 - 工作流管理

import json
import os
from typing import List, Dict, Any
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager
from agents_config import DESIGNER_PROMPT, CRITIC_PROMPT, CODER_PROMPT

class WorkflowManager:
    def __init__(self, api_key: str, model: str = "gpt-4"):
        """初始化工作流管理器"""
        self.api_key = api_key
        self.model = model
        self.agents = {}
        self.group_chat = None
        self.manager = None
        self.stream_callback = None
        self.current_mermaid = ""
        self.current_code = ""
        self.current_test_result = ""
        self.termination_count = 0
        
        # 设置环境变量
        os.environ["OPENAI_API_KEY"] = api_key
        
        # 初始化智能体
        self._initialize_agents()
        # 初始化群组聊天
        self._initialize_group_chat()
    
    def _initialize_agents(self):
        """初始化三个智能体"""
        # Designer Agent
        self.agents["designer"] = AssistantAgent(
            name="Designer",
            system_message=DESIGNER_PROMPT,
            llm_config={
                "model": self.model,
                "api_key": self.api_key,
                "temperature": 0.7,
            },
        )
        
        # Critic Agent
        self.agents["critic"] = AssistantAgent(
            name="Critic",
            system_message=CRITIC_PROMPT,
            llm_config={
                "model": self.model,
                "api_key": self.api_key,
                "temperature": 0.3,
            },
        )
        
        # Coder Agent
        self.agents["coder"] = AssistantAgent(
            name="Coder",
            system_message=CODER_PROMPT,
            llm_config={
                "model": self.model,
                "api_key": self.api_key,
                "temperature": 0.5,
            },
        )
        
        # User Proxy Agent (用于执行代码)
        self.agents["user_proxy"] = UserProxyAgent(
            name="UserProxy",
            system_message="用户代理，负责执行代码",
            code_execution_config={
                "work_dir": "coding",
                "use_docker": False,
            },
        )
    
    def _initialize_group_chat(self):
        """初始化群组聊天"""
        # 创建群组聊天
        self.group_chat = GroupChat(
            agents=[
                self.agents["designer"],
                self.agents["critic"],
                self.agents["coder"],
                self.agents["user_proxy"],
            ],
            messages=[],
            max_round=50,
            speaker_selection_method="round_robin",
        )
        
        # 创建群组聊天管理器
        self.manager = GroupChatManager(
            groupchat=self.group_chat,
            llm_config={
                "model": self.model,
                "api_key": self.api_key,
                "temperature": 0.3,
            },
            system_message="管理多智能体对话，确保流程顺畅进行",
        )
    
    def set_stream_callback(self, callback):
        """设置流式回调函数"""
        self.stream_callback = callback
    
    def _parse_agent_output(self, message: str) -> Dict[str, Any]:
        """解析智能体输出的JSON格式"""
        try:
            # 提取JSON部分
            if "```json" in message:
                json_str = message.split("```json")[1].split("```")[0].strip()
            else:
                json_str = message.strip()
            
            # 解析JSON
            data = json.loads(json_str)
            
            # 处理不同类型的输出
            if data.get("type") == "design":
                self.current_mermaid = data.get("mermaid", "")
            elif data.get("type") == "coder":
                self.current_code = data.get("code", "")
                self.current_test_result = data.get("test_result", "")
            
            return data
        except Exception as e:
            # 如果解析失败，返回错误信息
            return {
                "type": "error",
                "error": f"JSON解析失败: {str(e)}",
                "original_message": message,
            }
    
    def _stream_handler(self, text: str, **kwargs):
        """流式处理智能体输出"""
        if self.stream_callback:
            self.stream_callback(text)
    
    def is_termination_message(self, message):
        """检查是否为终止消息"""
        try:
            data = self._parse_agent_output(message)
            
            # 如果Critic批准且有代码和测试结果，认为任务完成
            if (data.get("type") == "critic" and 
                data.get("status") == "APPROVED" and 
                self.current_code and 
                self.current_test_result):
                return True
            return False
        except:
            return False
    
    def run(self, user_input: str):
        """运行工作流"""
        # 重置状态
        self.current_mermaid = ""
        self.current_code = ""
        self.current_test_result = ""
        self.termination_count = 0
        
        # 开始对话
        result = self.agents["user_proxy"].initiate_chat(
            self.manager,
            message=user_input,
            stream_callback=self._stream_handler,
            is_termination_msg=self.is_termination_message,
        )
        
        return {
            "mermaid": self.current_mermaid,
            "code": self.current_code,
            "test_result": self.current_test_result,
            "messages": self.group_chat.messages,
        }
