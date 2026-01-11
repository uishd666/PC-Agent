
import time
import core.utils as ex_utils
from core import WindowsOperation as WinOp

class WeChatAutomation:
    def __init__(self, operation_config):
        self.config = operation_config
        self.window_id = 0
        self.win_x = 0
        self.win_y = 0

    def send_message(self, contact, message):
        """发送消息主流程"""
        command_list = []
        
        # 确保微信运行并获取窗口信息
        WinOp.ensure_window_running("wechat")
        self.window_id, (self.win_x, self.win_y) = WinOp.get_window_info("微信")
        print(f"窗口ID: {self.window_id}, 位置: ({self.win_x}, {self.win_y})")

        # 激活微信窗口
        ex_utils.execute_command(f"xdotool windowactivate {self.window_id}", confirm_command=False)

        ex_utils.execute_command(f"xdotool key --window {self.window_id} Return", confirm_command=False)
        print("✅ 登陆微信")
        time.sleep(5)
        print("更新窗口ID")
        self.window_id, (self.win_x, self.win_y) = WinOp.get_window_info("微信")
        print(f"窗口ID: {self.window_id}, 位置: ({self.win_x}, {self.win_y})")

        # 解析相对坐标
        search_rel = self.config['search_box']
        choose_rel = self.config['choose_contact_user']
        input_rel = self.config['input_textarea']
        
        # 转换为绝对坐标
        search_abs = WinOp.to_abs_coords(self.win_x, self.win_y, *search_rel)
        choose_abs = WinOp.to_abs_coords(self.win_x, self.win_y, *choose_rel)
        input_abs = WinOp.to_abs_coords(self.win_x, self.win_y, *input_rel)

        # 构建命令列表
        commands = [
            (f"xdotool mousemove {search_abs[0]} {search_abs[1]} click 1", "点击搜索框"),
            (lambda: ex_utils.type_text_via_clipboard(contact), "输入联系人"),
            (f"sleep 1", "等待搜索"),
            (f"xdotool mousemove {choose_abs[0]} {choose_abs[1]} click 1", "选择联系人"),
            (f"sleep 0.5", "等待切换"),
            (f"xdotool mousemove {input_abs[0]} {input_abs[1]} click 1", "点击输入框"),
            (lambda: ex_utils.type_text_via_clipboard(message), "输入消息"),
            (f"sleep 1", "等待输入"),
            (f"xdotool key --window {self.window_id} Return", "发送消息"),
        ]
        
        # 执行命令
        print("\n开始执行自动化操作...")
        for i, (cmd, desc) in enumerate(commands, 1):
            print(f"[{i}/{len(commands)}] {desc}")
            if callable(cmd):
                cmd()  # 如果是函数则调用
            else:
                ex_utils.execute_command(cmd, confirm_command=False)
            time.sleep(0.2)  # 命令间微小间隔
        
        print("✅ 操作完成！")

# ==================== 使用示例 ====================
if __name__ == "__main__":
    operation_config = {
        'search_box': (100, 50),
        'choose_contact_user': (100, 120),
        'input_textarea': (100, 400),
    }
    
    automation = WeChatAutomation(operation_config)
    automation.send_message("文件传输助手", "Hello from Python!")