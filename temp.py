from core import WeChatAutomation
from core import utils as ex_utils
from core import WindowsOperation as WinOp
import yaml, time

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

# win_id, (win_x, win_y) = WinOp.get_window_info("微信")
# print("窗口ID:", win_id)
# print("窗口位置:", (win_x, win_y))
# search_abs = WinOp.to_abs_coords(win_x, win_y, config['operation']['search_box'][0], config['operation']['search_box'][1])
# choose_abs = WinOp.to_abs_coords(win_x, win_y, config['operation']['choose_contact_user'][0], config['operation']['choose_contact_user'][1])
# input_abs = WinOp.to_abs_coords(win_x, win_y, config['operation']['input_textarea'][0], config['operation']['input_textarea'][1])
# print("搜索框绝对坐标:", search_abs)
# print("选择联系人绝对坐标:", choose_abs)
# print("输入框绝对坐标:", input_abs)
# time.sleep(3)
# ex_utils.execute_command("xdotool mousemove {} {}".format(search_abs[0], search_abs[1]), confirm_command=False)
# time.sleep(3)
# ex_utils.execute_command("xdotool mousemove {} {}".format(choose_abs[0], choose_abs[1]), confirm_command=False)
# time.sleep(3)
# ex_utils.execute_command("xdotool mousemove {} {}".format(input_abs[0], input_abs[1]), confirm_command=False)
# exit()


wechat = WeChatAutomation(config['operation'])
wechat.send_message("文件传输助手", "这是一条测试消息。")