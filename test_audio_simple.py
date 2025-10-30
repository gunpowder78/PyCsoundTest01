import ctcsound
import time

def test_audio_devices_simple():
    """测试不同的音频设备播放正弦波"""
    
    # 创建一个简单的CSD文件，播放正弦波
    csd_content = """
<CsoundSynthesizer>
<CsOptions>
</CsOptions>

<CsInstruments>
sr = 48000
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
    with open("test_audio_simple.csd", "w") as f:
        f.write(csd_content)
    
    # 测试几个可能的设备
    devices_to_test = [
        ("默认设备", ""),
        ("Realtek Audio (WASAPI)", "-odac14"),
        ("Speakers (WDM-KS)", "-odac15"),
        ("Headphones 1 (WDM-KS)", "-odac16"),
        ("Headphones 2 (WDM-KS)", "-odac17"),
        ("Realtek Audio (WDM-KS)", "-odac21"),
    ]
    
    for name, device_option in devices_to_test:
        print(f"\n=== 测试设备: {name} ===")
        print(f"设备选项: {device_option}")
        print("即将播放3秒正弦波，请仔细聆听...")
        
        try:
            # 创建新的Csound实例
            cs = ctcsound.Csound()
            
            # 设置设备选项
            if device_option:
                cs.setOption(device_option)
            
            # 编译CSD文件
            ret = cs.compileCsd("test_audio_simple.csd")
            
            if ret == ctcsound.CSOUND_SUCCESS:
                print(f"设备 {name} 编译成功，正在播放...")
                cs.start()
                
                # 播放3秒
                start_time = time.time()
                while time.time() - start_time < 3:
                    cs.performKsmps()
                
                cs.stop()
                cs.cleanup()
                print(f"设备 {name} 测试完成")
            else:
                print(f"设备 {name} 编译失败或不可用")
            
            # 等待一下再测试下一个设备
            time.sleep(1)
            
        except Exception as e:
            print(f"设备 {name} 测试出错: {str(e)}")
            time.sleep(1)
    
    print("\n音频设备测试完成！")
    print("如果您听到了声音，请告诉我哪个设备成功播放了声音。")

if __name__ == "__main__":
    test_audio_devices_simple()