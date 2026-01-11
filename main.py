import pvporcupine
from pvrecorder import PvRecorder
import yaml
import os
from audio2text import record_and_transcribe, setup_whisper_model
from llm_api import GLMChat
import core.utils as ex_utils
from core import WeChatAutomation
from dotenv import load_dotenv
# 加载环境变量
load_dotenv()

glm = GLMChat()

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

model_path = config["base"]["model_path"]
device = config["base"]["device"]
model, processor = setup_whisper_model(model_path, device)

access_key = os.getenv("PVPORCUPINE_ACCESS_KEY")
keyword_paths = config["base"]["pvporcupine"]["keyword_paths"]
model_path = config["base"]["pvporcupine"]["model_path"]

porcupine = pvporcupine.create(
    access_key=access_key, 
    keyword_paths=keyword_paths,
    model_path=model_path
)
# porcupine = pvporcupine.create(
#     access_key=access_key, 
#     keywords=["hey siri"]
# )
recoder = PvRecorder(device_index=-1, frame_length=porcupine.frame_length)

wechat = WeChatAutomation(config['operation'])

try:
    recoder.start()
    print("唤醒词监听中...")
    while True:
        keyword_index = porcupine.process(recoder.read())
        if keyword_index >= 0:
            print("检测到唤醒词")
            text, _ = record_and_transcribe(
                duration=config["base"]["duration"],
                language=config["base"]["language"],
                model=model,
                processor=processor,
                show_result=True
            )

            while True:
                # 调用GLM API
                full_response = ""
                for chunk in glm.chat_stream(
                    model=config["llm"]["model"],
                    user_input=text,
                    temperature=config["llm"]["temperature"],
                    max_tokens=config["llm"]["max_tokens"]
                ):
                    print(chunk, end="", flush=True)
                    full_response += chunk
                print()

                # 逻辑处理
                if "Task-Over".lower() in full_response.lower():
                    glm.reset_conversation()
                    break

                misture_response, misture_type = ex_utils.misture_process(full_response)
                
                if misture_type == 3:
                    # 联系人+消息内容，结束本次交互
                    glm.reset_conversation()
                    wechat.send_message(misture_response[0], misture_response[1])
                    break

                if misture_type != 0:
                    text = str(misture_response)

            print("唤醒词监听中...")



except KeyboardInterrupt:
    recoder.stop()
finally:
    porcupine.delete()
    recoder.delete()