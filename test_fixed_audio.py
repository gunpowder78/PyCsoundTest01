import cv2
import numpy as np
import ctcsound
import time

def test_fixed_audio():
    """测试修复后的音频输出"""
    
    # 创建一个修复后的测试CSD文件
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
    with open("test_fixed_audio.csd", "w") as f:
        f.write(csd_content)
    
    print("正在测试修复后的音频输出...")
    
    try:
        # 创建Csound实例
        cs = ctcsound.Csound()
        
        # 设置设备选项
        cs.setOption("-odac16")
        
        # 编译CSD文件
        ret = cs.compileCsd("test_fixed_audio.csd")
        
        if ret == ctcsound.CSOUND_SUCCESS:
            print("CSD编译成功，开始播放...")
            cs.start()
            
            # 播放10秒，每秒改变一次音量
            start_time = time.time()
            while time.time() - start_time < 10:
                # 计算当前音量 (0.2 到 0.7 之间变化，确保有足够音量)
                elapsed = time.time() - start_time
                amplitude = 0.45 * (1 + np.sin(elapsed * 2))  # 在0.2和0.7之间振荡
                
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

def test_schlieren_fixed():
    """测试修复后的声化实验音频"""
    
    # 创建一个修复后的声化CSD文件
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

; 定义函数表
gi_sine ftgen 1, 0, 4096, 10, 1 ; 正弦波
gi_saw ftgen 2, 0, 4096, 7, 0, 4096, -1 ; 锯齿波

; 接收来自Python的通道
gk_brightness chnget "k_brightness"
gk_motion chnget "k_motion"

; 控制信号平滑
gkport_time = 0.05
gk_bright_smooth init 0
gk_motion_smooth init 0

instr 1
  i_base_freq = 60
  
  ; 平滑处理输入数据
  k_bright_smooth portk gk_brightness, gkport_time
  k_motion_smooth portk gk_motion, gkport_time
  
  ; Sub Bass
  a_sub oscil 0.7, i_base_freq, gi_sine
  
  ; Mid Bass
  a_mid vco2 1, i_base_freq, 4, 0.5
  
  ; 滤波器
  k_cutoff = k_motion_smooth * 1700 + 300
  a_mid_filt butlp a_mid, k_cutoff
  
  ; 混合
  a_bass_mix = a_sub + (a_mid_filt * 0.8)
  
  ; 修复：增加基础音量，确保即使亮度很低也有声音
  k_bass_amp = k_bright_smooth * 0.5 + 0.2  ; 添加基础音量0.2
  
  a_bass_out = a_bass_mix * k_bass_amp
  
  ; 输出
  out a_bass_out, a_bass_out
endin

instr 2
  ; 平滑处理输入数据
  k_bright_smooth portk gk_brightness, gkport_time
  k_motion_smooth portk gk_motion, gkport_time
  
  ; 和弦发声
  a_g1 vco2 0.2, 220, 4, 0.5
  a_g2 vco2 0.2, 261.63, 4, 0.5
  a_g3 vco2 0.2, 329.63, 4, 0.5
  a_g4 vco2 0.2, 392, 4, 0.5
  
  a_chord_clean = (a_g1 + a_g2 + a_g3 + a_g4)
  
  ; 失真效果器
  k_dist_pregain = k_motion_smooth * 14 + 1
  a_chord_distort distort1 a_chord_clean, k_dist_pregain, 0.5, 0, 0
  
  ; 修复：增加基础音量
  k_guitar_amp = k_motion_smooth * 0.3 + 0.1  ; 添加基础音量0.1
  a_guitar_out = a_chord_distort * k_guitar_amp
  
  ; 输出
  out a_guitar_out, a_guitar_out
endin

instr 3
  ; 从内部总线读取
  a_in_L, a_in_R in
  
  ; 混响
  a_rev_L, a_rev_R reverbsc a_in_L, a_in_R, 0.7, 5000
  
  ; 混合干湿信号
  a_final_L = a_in_L + a_rev_L * 0.3
  a_final_R = a_in_R + a_rev_R * 0.3
  
  ; 输出
  outs a_final_L, a_final_R
endin

</CsInstruments>
<CsScore>
; 启动乐器，持续10秒
i 1 0 10
i 2 0 10
i 3 0 10
e
</CsScore>
</CsoundSynthesizer>
"""
    
    # 将CSD内容写入文件
    with open("schlierensound_rock_fixed.csd", "w") as f:
        f.write(csd_content)
    
    print("\n正在测试修复后的声化音频...")
    
    try:
        # 创建Csound实例
        cs = ctcsound.Csound()
        
        # 设置设备选项
        cs.setOption("-odac16")
        
        # 编译CSD文件
        ret = cs.compileCsd("schlierensound_rock_fixed.csd")
        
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
    test_fixed_audio()
    
    # 等待一下
    time.sleep(2)
    
    # 测试2: 修复后的声化实验音频
    test_schlieren_fixed()
    
    print("\n测试完成！请告诉我哪个测试有声音，哪个没有声音。")