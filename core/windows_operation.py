import time, re
import core.utils as ex_utils

class WindowsOperation:
    
    @staticmethod
    def get_window_info(window_name="微信"):
        """获取窗口ID和位置"""
        # 获取窗口ID
        result = ex_utils.execute_command(
            f"xdotool search --onlyvisible --sync --name '{window_name}'", 
            confirm_command=False
        )
        if not result or not result.stdout.strip():
            raise Exception(f"未找到 '{window_name}' 窗口")
        
        window_ids = result.stdout.strip().split('\n')
        window_ids = [wid for wid in window_ids if wid.strip()]
        if not window_ids:
            raise Exception(f"未找到 '{window_name}' 窗口")
        
        window_id = min(window_ids, key=lambda x: int(x))
        if int(window_id) >= 60000000:
            raise Exception(f"窗口ID {window_id} 无效")
        
        # 获取窗口位置
        result = ex_utils.execute_command(f"xdotool getwindowgeometry --shell {window_id}", confirm_command=False)
        for line in result.stdout.split('\n'):
            if line.startswith('X='):
                win_x = int(line.split('=')[1])
            elif line.startswith('Y='):
                win_y = int(line.split('=')[1])
        
        print(f"✅ 窗口ID: {window_id}")
        print(f"📍 窗口位置: ({win_x}, {win_y})")

        return window_id, (win_x, win_y)
    
    @staticmethod
    def to_abs_coords(win_x, win_y, rel_x, rel_y):
        """相对坐标转绝对坐标"""
        return win_x + rel_x, win_y + rel_y

    @staticmethod
    def ensure_window_running(process_name="wechat"):
        """确保指定进程正在运行"""
        result = ex_utils.execute_command(f"wmctrl -l | grep -i '\\b{process_name}\\b'", confirm_command=False)

        if not result.stdout.strip():
            print(f"🚀 启动{process_name}...")
            ex_utils.execute_command(f"nohup {process_name} > /dev/null 2>&1 &", confirm_command=False)
            time.sleep(3)
        else:
            print(f"✅ {process_name}已在运行")
