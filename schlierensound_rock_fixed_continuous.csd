; =======================================================
; schlierensound_rock_fixed_continuous.csd
; 修复版本：确保声音连续，不受数据中断影响
; =======================================================

<CsoundSynthesizer>
<CsOptions>
-n -d -o dac  ; 实时音频输出, 抑制终端消息
</CsOptions>

<CsInstruments>
sr = 44100
ksmps = 32
nchnls = 2
0dbfs = 1.0

; 定义函数表
gi_sine ftgen 1, 0, 4096, 10, 1 ; 正弦波
gi_saw ftgen 2, 0, 4096, 7, 0, 4096, -1 ; 锯齿波

; ---- 全局"旋钮"(K-rate 通道) ----
; 接收来自 Python (OpenCV) 的数据
gk_brightness chnget "k_brightness" ; 接收亮度 (0-1)
gk_motion     chnget "k_motion"     ; 接收运动 (0-1)

; ---- 控制信号平滑 (非常重要!) ----
; 防止 OpenCV 的数据跳变导致音频爆音
gkport_time      = 0.05 ; 平滑时间(秒)
gk_bright_smooth init 0.5 ; 初始化为中间值
gk_motion_smooth init 0.5 ; 初始化为中间值

; =======================================================
; 乐器 1: "贝斯音墙" (Instr 1) - 修复版
; 确保始终有基础音量，不受数据中断影响
; =======================================================
instr 1
  i_base_freq = 60 ; 基频 (B1)
  
  ; 平滑处理输入数据
  k_bright_smooth portk gk_brightness, gkport_time
  k_motion_smooth portk gk_motion, gkport_time
  
  ; 确保有基础值，防止静音
  k_bright_safe = (k_bright_smooth == 0 ? 0.1 : k_bright_smooth)
  k_motion_safe = (k_motion_smooth == 0 ? 0.1 : k_motion_smooth)
  
  ; 1. Sub Bass (纯净的正弦波) - 负责"厚度"
  a_sub oscil 0.7, i_base_freq, gi_sine
  
  ; 2. Mid Bass (带滤波的锯齿波) - 负责"质感"
  a_mid vco2 1, i_base_freq, 4, 0.5 ; 使用 vco2, 振幅=1, 频率=i_base_freq, 波形=4(锯齿波), 相位=0.5
  
  ; **【Vibe 映射 1】**
  ; 用"运动"控制低通滤波器的截止频率
  ; 运动=0 -> 300Hz (沉闷), 运动=1 -> 2000Hz (明亮/有侵略性)
  k_cutoff = k_motion_safe * 1700 + 300 ; (Line 43: 此行现在应该可以正常工作)
  a_mid_filt butlp a_mid, k_cutoff ; 4阶低通滤波器
  
  ; 混合 Sub 和 Mid
  a_bass_mix = a_sub + (a_mid_filt * 0.8)

  ; **【Vibe 映射 2】**
  ; 用"亮度"控制贝斯的总音量 - 添加基础音量
  k_bass_base_amp = 0.1 ; 基础音量，确保始终有声音
  k_bass_mod_amp = k_bright_safe * 0.4 ; 调制音量
  k_bass_amp = k_bass_base_amp + k_bass_mod_amp
  
  a_bass_out = a_bass_mix * k_bass_amp
  
  ; 输出到混音总线
  out a_bass_out, a_bass_out
endin


; =======================================================
; 乐器 2: "失真电吉他和弦" (Instr 2) - 修复版
; 确保始终有基础音量，不受数据中断影响
; =======================================================
instr 2
  ; 平滑处理输入数据
  k_bright_smooth portk gk_brightness, gkport_time
  k_motion_smooth portk gk_motion, gkport_time
  
  ; 确保有基础值，防止静音
  k_motion_safe = (k_motion_smooth == 0 ? 0.1 : k_motion_smooth)
  
  ; 1. 和弦发声 (Am7 和弦: A, C, E, G)
  a_g1 vco2 0.2, 220, 4, 0.5    ; A3
  a_g2 vco2 0.2, 261.63, 4, 0.5 ; C4
  a_g3 vco2 0.2, 329.63, 4, 0.5 ; E4
  a_g4 vco2 0.2, 392, 4, 0.5    ; G4
  
  a_chord_clean = (a_g1 + a_g2 + a_g3 + a_g4)
  
  ; 2. 失真效果器
  ; **【Vibe 映射 3】**
  k_dist_base = 1.0 ; 基础失真度，确保始终有声音
  k_dist_mod = k_motion_safe * 14 ; 调制失真度
  k_dist_pregain = k_dist_base + k_dist_mod
  
  a_chord_distort distort1 a_chord_clean, k_dist_pregain, 0.5, 0, 0
  
  ; **【Vibe 映射 4】**
  ; 添加基础音量，确保始终有声音
  k_guitar_base_amp = 0.05 ; 基础音量
  k_guitar_mod_amp = k_motion_safe * 0.25 ; 调制音量
  k_guitar_amp = k_guitar_base_amp + k_guitar_mod_amp
  
  a_guitar_out = a_chord_distort * k_guitar_amp
  
  ; 输出到混音总线
  out a_guitar_out, a_guitar_out
endin


; =======================================================
; 乐器 3: "总线混响" (Instr 3)
; 给声音增加一点空间感
; =======================================================
instr 3
  ; 从内部总线读取 instr 1 和 2 的声音
  a_in_L, a_in_R in
  
  ; 'reverbsc' 是一个高质量的立体声混响
  a_rev_L, a_rev_R reverbsc a_in_L, a_in_R, 0.7, 5000
  
  ; 混合干(Dry)信号和湿(Wet)信号
  a_final_L = a_in_L + a_rev_L * 0.3
  a_final_R = a_in_R + a_rev_R * 0.3
  
  ; 输出到声卡
  outs a_final_L, a_final_R
endin

</CsInstruments>
<CsScore>
; 启动乐器，从0秒开始，持续60秒 (测试用)
i 1 0 60  ; 启动"贝斯音墙"
i 2 0 60  ; 启动"失真吉他"
i 3 0 60  ; 启动"总线混响"
e
</CsScore>
</CsoundSynthesizer>