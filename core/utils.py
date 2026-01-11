import subprocess
import base64, re

def screenshot_with_ffmpeg_smart():

    # 自动获取屏幕分辨率
    try:
        cmd = "xrandr | grep '*' | head -1 | awk '{print $1}'"
        size = subprocess.check_output(cmd, shell=True).decode().strip()
    except:
        size = "1920x1080"  # 默认
    
    cmd = ['ffmpeg', '-f', 'x11grab', '-video_size', size,
           '-i', ':0.0', '-vframes', '1', '-f', 'image2pipe', '-vcodec', 'png', '-']
    
    result = subprocess.run(cmd, capture_output=True, check=True)
    return base64.b64encode(result.stdout).decode('utf-8')


def execute_command(command: str, confirm_command=True) -> dict:
    # 确认执行命令
    if confirm_command:
        confirm = input(f"确认执行命令: {command} (Y/n): ")
        if confirm.lower() == 'n':
            return {"stdout": "用户取消本次操作", "stderr": "用户取消本次操作", "returncode": 1}

    try:
        print(f"执行命令: {command}")
        result = subprocess.run(
            command, 
            shell=True, 
            check=True, 
            text=True, 
            capture_output=True
        )
        return result
    except subprocess.CalledProcessError as e:
        return e

def extract_commands(text: str):
    """
    参数:
        text: 包含命令的文本
    返回:
        命令字符串列表，如果没有匹配则返回空列表
    """
    pattern = r'【(.*?)】'
    matches = re.findall(pattern, text, re.DOTALL)
    
    # 清理每个匹配的命令（去除首尾空白）
    return [match.strip() for match in matches if match.strip()]

def extract_contact_and_message(text: str):
    """
    参数:
        text: 包含联系人和消息内容的文本
    返回:
        元组 (联系人名称, 消息内容) 如果匹配成功，否则返回 None
    """
    pattern = r'\$([^:]+):(.*?)\$'
    match = re.search(pattern, text, re.DOTALL)
    
    if match:
        contact = match.group(1).strip()
        message = match.group(2).strip()
        return contact, message
    return None, None

def misture_process(llm_response: str) -> tuple[str|None|tuple[str, str], int]:
    """
    0: 其他
    1: 执行命令
    2: 截屏
    3: 联系人+消息内容
    """
    # 尝试提取命令
    command_list = extract_commands(llm_response)
    if command_list:
        print("="*20,"执行命令","="*20)
        output_list = []
        for command in command_list:
            output = execute_command(command)
            print(output)
            output_list.append({"command": command, "output": output})
        return output_list, 1

    # 尝试截屏
    if "需要使用桌面窗口截屏" in llm_response:
        print("="*20,"桌面窗口截屏","="*20)
        screenshot_base64 = screenshot_with_ffmpeg_smart()
        return screenshot_base64, 2

    # 尝试提取联系人和消息内容
    contact, message = extract_contact_and_message(llm_response)
    if contact and message:
        print("="*20,"联系人和消息内容","="*20)
        print(f"联系人: {contact}")
        print(f"消息内容: {message}")
        return (contact, message), 3

    # 其他
    return None, 0

def type_text_via_clipboard(text):

    # 1. 复制到剪贴板（依赖 xclip）
    subprocess.run(
        ["xclip", "-selection", "clipboard"],
        input=text.encode('utf-8'),
        check=True
    )
    
    # 2. 粘贴
    subprocess.run(["xdotool", "key", "shift+Insert"])