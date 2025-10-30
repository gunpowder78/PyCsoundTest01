import cv2
import numpy as np
import ctcsound
import time

def test_audio_output():
    """测试音频输出，检查是否有声音"""
    
    # 创建一个简单的测试CSD文件，产生持续的音频信号
    csd_content = """
<CsoundSynthesizer>
<CsOptions>
-n -d -odac16  ; 使用耳机设备1
</CsOptions>

<CsInstruments>
sr = 44100
ksmps = 32
nchnls = 2
0dbfs = 1.0

; 定义正弦波函数表
gi_sine ftgen 1, 0, 4096, 10, 1

; 接收来自Python的通道
gk_test chnget "k_test"

instr 1
  ; 播放440Hz的正弦波，振幅由通道控制
  k_amp port gk_test, 0.1  ; 平滑处理
  a_out oscil k_amp, 440, gi_sine
  outs a_out, a_out
endin

</CsInstruments>
<CsScore>
; 启动乐器，持续10秒
i 1 0 10
e
</CsScore>
</CsoundSynthesizer>
"""
    
    # 将CSD内容写入文件
    with open("test_audio_output.csd", "w") as f:
        f.write(csd_content)
    
    print("正在测试音频输出...")
    
    try:
        # 创建Csound实例
        cs = ctcsound.Csound()
        
        # 设置设备选项
        cs.setOption("-odac16")
        
        # 编译CSD文件
        ret = cs.compileCsd("test_audio_output.csd")
        
        if ret == ctcsound.CSOUND_SUCCESS:
            print("CSD编译成功，开始播放...")
            cs.start()
            
            # 播放10秒，每秒改变一次音量
            start_time = time.time()
            while time.time() - start_time < 10:
                # 计算当前音量 (0.0 到 0.5 之间变化)
                elapsed = time.time() - start_time
                amplitude = 0.25 * (1 + np.sin(elapsed * 2))  # 在0.0和0.5之间振荡
                
                # 设置通道值
                cs.setControlChannel("k_test", amplitude)
                
                # 渲染音频
                cs.performKsmps()
                
                # 每秒打印一次
                if int(elapsed) != int(elapsed - 0.016):
                    print(f"播放中... 音量: {amplitude:.2f}")
            
            cs.stop()
            cs.cleanup()
            print("音频测试完成")
        else:
            print("CSD编译失败")
            
    except Exception as e:
        print(f"测试出错: {str(e)}")

def test_schlieren_audio():
    """测试声化实验的音频输出，但不处理视频"""
    
    print("\n正在测试声化实验的音频部分...")
    
    try:
        # 创建Csound实例
        cs = ctcsound.Csound()
        
        # 设置设备选项
        cs.setOption("-odac16")
        
        # 编译声化实验的CSD文件
        ret = cs.compileCsd("schlierensound_rock_headphones.csd")
        
        if ret == ctcsound.CSOUND_SUCCESS:
            print("声化CSD编译成功，开始播放...")
            cs.start()
            
            # 播放10秒，每秒改变一次亮度和运动值
            start_time = time.time()
            while time.time() - start_time < 10:
                # 计算当前值 (0.0 到 1.0 之间变化)
                elapsed = time.time() - start_time
                brightness = 0.5 * (1 + np.sin(elapsed))  # 在0.0和1.0之间振荡
                motion = 0.5 * (1 + np.cos(elapsed))     # 在0.0和1.0之间振荡
                
                # 设置通道值
                cs.setControlChannel("k_brightness", brightness)
                cs.setControlChannel("k_motion", motion)
                
                # 渲染音频
                cs.performKsmps()
                
                # 每秒打印一次
                if int(elapsed) != int(elapsed - 0.016):
                    print(f"播放中... 亮度: {brightness:.2f}, 运动: {motion:.2f}")
            
            cs.stop()
            cs.cleanup()
            print("声化音频测试完成")
        else:
            print("声化CSD编译失败")
            
    except Exception as e:
        print(f"声化测试出错: {str(e)}")

if __name__ == "__main__":
    # 测试1: 简单音频输出
    test_audio_output()
    
    # 等待一下
    time.sleep(2)
    
    # 测试2: 声化实验的音频部分
    test_schlieren_audio()
    
    print("\n测试完成！请告诉我哪个测试有声音，哪个没有声音。")