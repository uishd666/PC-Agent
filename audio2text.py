import numpy as np
from pvrecorder import PvRecorder
import time
import torch
from transformers import AutoProcessor, AutoModelForSpeechSeq2Seq
from typing import Optional, Tuple
import warnings

def setup_whisper_model(model_path: str, device: str = "cpu"):
    """
    初始化Whisper模型（只需调用一次）
    
    参数:
        model_path: 模型路径
        device: 运行设备 ('cpu' 或 'cuda')
    
    返回:
        tuple: (model, processor) 或 (None, None) 失败时
    """
    try:
        print("正在加载Whisper模型...")
        
        processor = AutoProcessor.from_pretrained(model_path)
        model = AutoModelForSpeechSeq2Seq.from_pretrained(
            model_path,
            torch_dtype=torch.float32 if device == "cpu" else torch.float16,
            low_cpu_mem_usage=True
        )
        
        model.to(device)
        model.eval()
        
        print(f"✓ Whisper模型加载完成 (设备: {device})")
        return model, processor
        
    except Exception as e:
        print(f"✗ 模型加载失败: {e}")
        return None, None

def record_audio(duration: int = 5, 
                 sample_rate: int = 16000,
                 device_index: int = -1,
                 show_progress: bool = True) -> Optional[np.ndarray]:
    """
    录制音频
    
    参数:
        duration: 录音时长(秒)
        sample_rate: 采样率
        device_index: 音频设备索引 (-1=默认设备)
        show_progress: 是否显示进度
    
    返回:
        audio_data: 音频数据 或 None 失败时
    """
    if show_progress:
        print(f"准备录音，时长: {duration}秒")
        time.sleep(0.5)
        print("请说话...")
    
    recorder = PvRecorder(device_index=device_index, frame_length=512)
    frames = []
    
    try:
        recorder.start()
        if show_progress:
            print("● 正在录音...", end="", flush=True)
        
        frames_to_record = sample_rate * duration // 512
        
        for i in range(frames_to_record):
            frame = recorder.read()
            frames.append(frame)
            if show_progress and i % 10 == 0:
                print(".", end="", flush=True)
        
        if show_progress:
            print("\n✓ 录音完成")
        
    except Exception as e:
        if show_progress:
            print(f"\n✗ 录音错误: {e}")
        return None
    finally:
        recorder.stop()
        recorder.delete()
    
    # 转换并标准化音频数据
    audio_data = np.concatenate(frames, axis=0).astype(np.float32)
    audio_data = audio_data / 32768.0
    
    return audio_data

def transcribe_audio(model, processor, audio_data, 
                     language: str = "zh",
                     sample_rate: int = 16000,
                     show_progress: bool = True) -> Optional[str]:
    """
    将音频转换为文本
    
    参数:
        model: Whisper模型
        processor: Whisper处理器
        audio_data: 音频数据
        language: 语言代码
        sample_rate: 采样率
        show_progress: 是否显示进度
    
    返回:
        text: 识别的文本 或 None 失败时
    """
    if model is None or processor is None:
        warnings.warn("模型或处理器未初始化")
        return None
    
    if show_progress:
        print("正在识别语音...", end="", flush=True)
    
    try:
        start_time = time.time()
        
        # 准备语言token
        forced_decoder_ids = processor.get_decoder_prompt_ids(
            language=language, 
            task="transcribe"
        )
        
        # 处理音频输入
        inputs = processor(
            audio_data,
            sampling_rate=sample_rate,
            return_tensors="pt"
        )
        
        # 生成文本
        with torch.no_grad():
            predicted_ids = model.generate(
                inputs.input_features,
                forced_decoder_ids=forced_decoder_ids,
                max_length=448
            )
        
        # 解码结果
        transcription = processor.batch_decode(
            predicted_ids,
            skip_special_tokens=True
        )[0]
        
        elapsed = time.time() - start_time
        if show_progress:
            print(f"\n✓ 识别完成 (耗时: {elapsed:.2f}秒)")
        
        return transcription.strip()
        
    except Exception as e:
        if show_progress:
            print(f"\n✗ 识别错误: {e}")
        return None

def record_and_transcribe(duration: int = 5,
                         language: str = "zh",
                         model: Optional[AutoModelForSpeechSeq2Seq] = None,
                         processor: Optional[AutoProcessor] = None,
                         model_path: Optional[str] = None,
                         device: str = "cpu",
                         sample_rate: int = 16000,
                         show_result: bool = True) -> Tuple[Optional[str], Optional[np.ndarray]]:
    """
    录音转文本函数（支持预加载模型）
    
    参数:
        duration: 录音时长(秒)
        language: 语言代码 ('zh', 'en', 'auto'等)
        model: 预加载的Whisper模型（可选）
        processor: 预加载的Whisper处理器（可选）
        model_path: 模型路径（如果未提供model/processor则自动加载）
        device: 运行设备
        sample_rate: 采样率
        show_result: 是否显示结果
    
    返回:
        tuple: (识别文本, 音频数据) 或 (None, None) 失败时
    """
    # 1. 如果未提供模型，则加载模型（兼容旧用法）
    if model is None or processor is None:
        if model_path is None:
            print("错误：请提供model_path或预加载的model/processor")
            return None, None
        
        model, processor = setup_whisper_model(model_path, device)
        if model is None:
            return None, None
    
    # 2. 录音
    audio_data = record_audio(duration, sample_rate, show_progress=show_result)
    if audio_data is None:
        return None, None
    
    # 3. 转文本
    text = transcribe_audio(model, processor, audio_data, language, sample_rate, show_result)
    
    # 4. 显示结果
    if text and show_result:
        print("\n" + "=" * 50)
        print(f"识别结果:\n{text}")
        print("=" * 50)
    
    return text, audio_data


# ========== 使用示例 ==========
if __name__ == "__main__":
    import yaml
    
    # 加载配置
    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)
    
    model_path = config["base"]["model_path"]
    language = config["base"]["language"]
    device = config["base"].get("device", "cpu")
    
    # ===== 示例1: 预加载模型并重复使用（推荐）=====
    print("=== 示例1: 预加载模型并多次使用 ===")
    
    # 1. 一次性加载模型
    model, processor = setup_whisper_model(model_path, device)
    
    if model is not None:
        # 2. 多次使用，无需重复加载
        for i in range(3):
            print(f"\n--- 第 {i+1} 次录音 ---")
            text, _ = record_and_transcribe(
                duration=5,
                language=language,
                model=model,          # 传入预加载的模型
                processor=processor,  # 传入预加载的处理器
                show_result=True
            )
            print(f"返回的文本: {text}")
        
        # 3. 使用完成后清理资源
        print("\n=== 清理模型资源 ===")
        del model, processor
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    
    # ===== 示例2: 兼容旧用法（每次重新加载）=====
    print("\n\n=== 示例2: 旧用法（每次自动加载模型）===")
    text, _ = record_and_transcribe(
        duration=5,
        language=language,
        model_path=model_path,  # 提供路径即可
        device=device,
        show_result=True
    )
    print(f"返回的文本: {text}")