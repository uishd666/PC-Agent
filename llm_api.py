from openai import OpenAI
import os
from typing import List, Dict, Generator
import yaml

class GLMChat:
    def __init__(self):
        """初始化GLM客户端"""
        self.client = OpenAI(
            base_url=os.getenv("BASE_URL"),
            api_key=os.getenv("API_KEY")
        )
        with open("config.yaml", "r") as f:
            config = yaml.safe_load(f)
        prompt_path = config['llm']["system_prompt"]
        with open(prompt_path, "r") as f:
            self.system_prompt = f.read()

        self.conversation_history = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": "好友列表: {}".format(str(config['llm']["contract_list"]))}
        ]
        self.init_history = self.conversation_history.copy()

    
    def chat_stream(self, 
                    model: str,
                    user_input: str, 
                    temperature: float = 0.65,
                    max_tokens: int = 1024) -> Generator[str, None, str]:
        """
        流式对话
        
        Args:
            model: 模型名称
            user_input: 用户输入
            temperature: 温度参数，控制随机性
            max_tokens: 最大token数
            
        Returns:
            生成器：实时返回每个token
            字符串：完整回复内容
        """
        # 添加用户消息到历史记录
        self.conversation_history.append({"role": "user", "content": user_input})
        
        # 准备消息
        messages = self.conversation_history[:]
        
        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True
        )
        
        full_response = ""
        
        try:
            for chunk in response:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    yield content
        
        finally:
            # 添加助手回复到历史记录
            if full_response:
                self.conversation_history.append({"role": "assistant", "content": full_response})
    
    def chat(self, 
            user_input: str, 
            temperature: float = 0.65,
            max_tokens: int = 1024) -> str:
        """
        非流式对话（一次性返回完整回复）
        
        Args:
            user_input: 用户输入
            temperature: 温度参数
            max_tokens: 最大token数
            
        Returns:
            完整回复字符串
        """
        response_stream = self.chat_stream(user_input, temperature, max_tokens)
        
        full_response = ""
        for chunk in response_stream:
            full_response += chunk
        
        return full_response
    
    def reset_conversation(self):
        """重置对话历史"""
        self.conversation_history = self.init_history.copy()
    
    def get_history(self) -> List[Dict]:
        """获取对话历史"""
        return self.conversation_history.copy()


# 使用示例
def main():
    # 创建聊天实例
    glm = GLMChat()
    
    print("GLM-4-9B-0414 模型")
    print("输入 '退出' 结束对话")
    print("输入 '重置' 清空历史")
    print("输入 '历史' 查看对话历史")
    print("=" * 50)
    
    while True:
        try:
            user_input = input("\n你: ").strip()
            
            if user_input.lower() == '退出':
                print("再见！")
                break
            elif user_input.lower() == '重置':
                glm.reset_conversation()
                print("对话历史已清空")
                continue
            elif user_input.lower() == '历史':
                history = glm.get_history()
                for msg in history:
                    role = "用户" if msg["role"] == "user" else "助手"
                    print(f"{role}: {msg['content'][:100]}...")
                continue
            
            # 流式回复
            print("\n助手: ", end="", flush=True)
            
            full_response = ""
            for chunk in glm.chat_stream(user_input):
                print(chunk, end="", flush=True)
                full_response += chunk
            
            print()  # 换行
            
        except KeyboardInterrupt:
            print("\n\n对话已中断")
            break
        except Exception as e:
            print(f"\n发生错误: {e}")
            continue


if __name__ == "__main__":
    main()