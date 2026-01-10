import pvporcupine
from pvrecorder import PvRecorder
import yaml
from audio2text import record_and_transcribe, setup_whisper_model
from llm_api import GLMChat

glm = GLMChat()

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

model_path = config["base"]["model_path"]
device = config["base"]["device"]
model, processor = setup_whisper_model(model_path, device)

access_key = config["base"]["pvporcupine"]["access_key"]
keyword_paths = config["base"]["pvporcupine"]["keyword_paths"]
model_path = config["base"]["pvporcupine"]["model_path"]

porcupine = pvporcupine.create(
    access_key=access_key, 
    keyword_paths=keyword_paths,
    model_path=model_path
)
recoder = PvRecorder(device_index=-1, frame_length=porcupine.frame_length)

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
            print(f"返回的文本: {text}")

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
            print("唤醒词监听中...")



except KeyboardInterrupt:
    recoder.stop()
finally:
    porcupine.delete()
    recoder.delete()