import numpy as np
import sounddevice as sd
import time

# 中央C频率 (261.63 Hz)
frequency = 261.63
duration = 10  # 10秒
sample_rate = 44100  # 采样率

# 生成时间数组
t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)

# 生成正弦波
sine_wave = 0.5 * np.sin(2 * np.pi * frequency * t)

# 播放正弦波
print(f"播放中央C ({frequency} Hz) 正弦波，持续 {duration} 秒...")
sd.play(sine_wave, sample_rate)
sd.wait()  # 等待播放完成

print("播放完成")