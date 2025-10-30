import ctcsound
import time

def test_all_audio_devices():
    """测试所有可用的音频设备"""
    
    # 创建一个简单的测试CSD文件
    csd_content = """
<CsoundSynthesizer>
<CsOptions>
</CsOptions>

<CsInstruments>
sr = 44100
ksmps = 32
nchnls = 2
0dbfs = 1.0

; 定义正弦波函数表
gi_sine ftgen 1, 0, 4096, 10, 1

instr 1
  ; 播放440Hz的正弦波，持续2秒
  a_out oscil 0.5, 440, gi_sine
  outs a_out, a_out
endin

</CsInstruments>
<CsScore>
; 播放一次正弦波
i 1 0 2
e
</CsScore>
</CsoundSynthesizer>
"""
    
    # 将CSD内容写入文件
    with open("test_all_devices.csd", "w") as f:
        f.write(csd_content)
    
    # 测试设备ID范围
    print("正在测试所有可用的音频设备...")
    print("注意：请仔细聆听每个设备的声音，并记下哪个设备有声音。")
    print("按Enter键继续到下一个设备测试...")
    
    # 测试默认设备
    print("\n=== 测试默认设备 ===")
    try:
        cs = ctcsound.Csound()
        ret = cs.compileCsd("test_all_devices.csd")
        
        if ret == ctcsound.CSOUND_SUCCESS:
            print("默认设备编译成功，正在播放...")
            cs.start()
            
            # 播放2秒
            start_time = time.time()
            while time.time() - start_time < 2:
                cs.performKsmps()
            
            cs.stop()
            cs.cleanup()
            print("默认设备测试完成")
        else:
            print("默认设备编译失败")
    except Exception as e:
        print(f"默认设备测试出错: {str(e)}")
    
    input("按Enter键继续测试其他设备...")
    
    # 测试设备ID 0-34
    for device_id in range(0, 35):
        print(f"\n=== 测试设备ID: {device_id} ===")
        
        try:
            cs = ctcsound.Csound()
            
            # 设置设备选项
            cs.setOption(f"-odac{device_id}")
            
            # 编译CSD文件
            ret = cs.compileCsd("test_all_devices.csd")
            
            if ret == ctcsound.CSOUND_SUCCESS:
                print(f"设备ID {device_id} 编译成功，正在播放...")
                cs.start()
                
                # 播放2秒
                start_time = time.time()
                while time.time() - start_time < 2:
                    cs.performKsmps()
                
                cs.stop()
                cs.cleanup()
                print(f"设备ID {device_id} 测试完成")
            else:
                print(f"设备ID {device_id} 编译失败或不可用")
            
        except Exception as e:
            print(f"设备ID {device_id} 测试出错: {str(e)}")
        
        # 等待用户确认
        user_input = input("听到声音了吗？(y/n/q跳过): ")
        if user_input.lower() == 'y':
            print(f"设备ID {device_id} 有声音！")
        elif user_input.lower() == 'q':
            break
    
    print("\n音频设备测试完成！")
    print("请告诉我哪个设备ID有声音，我们将使用该设备进行声化实验。")

if __name__ == "__main__":
    test_all_audio_devices()