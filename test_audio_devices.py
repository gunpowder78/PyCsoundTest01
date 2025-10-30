import ctcsound
import time

def test_audio_devices():
    """测试不同的音频设备播放正弦波"""
    
    # 创建一个简单的CSD文件，播放正弦波
    csd_content = """
<CsoundSynthesizer>
<CsOptions>
-o dac
</CsOptions>

<CsInstruments>
sr = 44100
ksmps = 32
nchnls = 2
0dbfs = 1.0

; 定义正弦波函数表
gi_sine ftgen 1, 0, 4096, 10, 1

instr 1
  ; 播放440Hz的正弦波，持续3秒
  a_out oscil 0.5, 440, gi_sine
  outs a_out, a_out
endin

</CsInstruments>
<CsScore>
; 播放一次正弦波
i 1 0 3
e
</CsScore>
</CsoundSynthesizer>
"""
    
    # 将CSD内容写入临时文件
    with open("test_audio.csd", "w") as f:
        f.write(csd_content)
    
    # 获取可用的音频设备列表
    cs = ctcsound.Csound()
    
    # 获取设备数量
    print("正在获取音频设备列表...")
    
    # 创建Csound实例并编译
    cs = ctcsound.Csound()
    
    # 首先尝试不指定设备，看看默认输出
    print("\n=== 测试默认音频设备 ===")
    ret = cs.compileCsd("test_audio.csd")
    if ret == ctcsound.CSOUND_SUCCESS:
        print("默认设备编译成功，正在播放3秒正弦波...")
        cs.start()
        start_time = time.time()
        while time.time() - start_time < 3:  # 播放3秒
            cs.performKsmps()
        cs.stop()
        cs.cleanup()
        print("默认设备测试完成")
    else:
        print("默认设备编译失败")
    
    # 尝试不同的设备ID
    for device_id in range(0, 10):  # 测试前10个设备
        print(f"\n=== 测试设备ID: {device_id} ===")
        
        cs = ctcsound.Csound()
        cs.setOption(f"-odac{device_id}")  # 指定设备ID
        
        ret = cs.compileCsd("test_audio.csd")
        if ret == ctcsound.CSOUND_SUCCESS:
            print(f"设备 {device_id} 编译成功，正在播放3秒正弦波...")
            cs.start()
            start_time = time.time()
            while time.time() - start_time < 3:  # 播放3秒
                cs.performKsmps()
            cs.stop()
            cs.cleanup()
            print(f"设备 {device_id} 测试完成")
        else:
            print(f"设备 {device_id} 编译失败或不可用")
    
    print("\n音频设备测试完成！")

if __name__ == "__main__":
    test_audio_devices()