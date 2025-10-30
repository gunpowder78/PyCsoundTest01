import ctcsound
import time

def test_all_audio_devices_auto():
    """自动测试所有可用的音频设备"""
    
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
    with open("test_all_devices_auto.csd", "w") as f:
        f.write(csd_content)
    
    print("正在自动测试所有可用的音频设备...")
    print("注意：请仔细聆听每个设备的声音。")
    
    # 测试默认设备
    print("\n=== 测试默认设备 ===")
    try:
        cs = ctcsound.Csound()
        ret = cs.compileCsd("test_all_devices_auto.csd")
        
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
    
    # 等待2秒
    time.sleep(2)
    
    # 测试设备ID 0-34
    working_devices = []
    
    for device_id in range(0, 35):
        print(f"\n=== 测试设备ID: {device_id} ===")
        
        try:
            cs = ctcsound.Csound()
            
            # 设置设备选项
            cs.setOption(f"-odac{device_id}")
            
            # 编译CSD文件
            ret = cs.compileCsd("test_all_devices_auto.csd")
            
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
                working_devices.append(device_id)
            else:
                print(f"设备ID {device_id} 编译失败或不可用")
            
        except Exception as e:
            print(f"设备ID {device_id} 测试出错: {str(e)}")
        
        # 等待1秒再测试下一个设备
        time.sleep(1)
    
    print("\n音频设备测试完成！")
    if working_devices:
        print(f"以下设备ID可以正常工作: {working_devices}")
        print("请选择其中一个设备ID用于声化实验。")
    else:
        print("没有找到可以正常工作的设备ID。")
        print("可能需要使用默认设备（不指定设备ID）。")

if __name__ == "__main__":
    test_all_audio_devices_auto()