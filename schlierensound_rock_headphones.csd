; =======================================================
; schlierensound_rock_headphones.csd
; 一个用于 Python 实时控制的"贝斯与失真吉他"黑盒
; 修改版本：指定耳机设备输出
; =======================================================

<CsoundSynthesizer>
<CsOptions>
-n -d -odac  ; 实时音频输出, 抑制终端消息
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
; 【【【 修复 1: chn_k -> chnget 】】】
gk_brightness chnget "k_brightness" ; 接收亮度 (0-1)
gk_motion     chnget "k_motion"     ; 接收运动 (0-1)
gk_vorticity  chnget "k_vorticity"  ; 接收涡度 (0-1)
gk_divergence chnget "k_divergence" ; 接收散度 (0-1)
gk_turbulence chnget "k_turbulence" ; 接收湍流强度 (0-1)

; ---- 控制信号平滑 (非常重要!) ----
; 防止 OpenCV 的数据跳变导致音频爆音
gkport_time      = 0.05 ; 平滑时间(秒)
gk_bright_smooth init 0
gk_motion_smooth init 0

; =======================================================
; 乐器 1: "贝斯音墙" (Instr 1)
; 由"亮度"控制音量，由"涡度"控制滤波器，由"散度"控制调制
; 修改为连续发声模式，适应稀疏数据
; =======================================================
instr 1
  i_base_freq = 60 ; 基频 (B1)
  
  ; 平滑处理输入数据
  k_bright_smooth portk gk_brightness, gkport_time
  k_vorticity_smooth portk gk_vorticity, gkport_time
  k_divergence_smooth portk gk_divergence, gkport_time
  
  ; 连续发声逻辑：使用包络发生器确保声音连续
  ; 即使输入数据稀疏，也能保持基础声音
  k_contour linsegr 0, 0.1, 1, 0.5, 1, 0.1, 0 ; 慢速启动，保持，慢速衰减
  
  ; 1. Sub Bass (纯净的正弦波) - 负责"厚度"
  ; 基础音量加上受亮度控制的调制
  k_sub_base_amp = 0.3  ; 基础音量，确保始终有声音
  k_sub_mod_amp = k_bright_smooth * 0.4  ; 受亮度调制的部分
  a_sub oscil k_sub_base_amp + k_sub_mod_amp, i_base_freq, gi_sine
  
  ; 2. Mid Bass (带滤波的锯齿波) - 负责"质感"
  ; 【【【 修复 2: saw -> vco2 】】】
  a_mid vco2 0.5, i_base_freq, 4, 0.5 ; 使用 vco2, 振幅=0.5, 频率=i_base_freq, 波形=4(锯齿波), 相位=0.5
  
  ; **【Vibe 映射 1】**
  ; 用"涡度"控制低通滤波器的截止频率
  ; 涡度=0 -> 300Hz (沉闷), 涡度=1 -> 2000Hz (明亮/有侵略性)
  k_cutoff = k_vorticity_smooth * 1700 + 300 ; (Line 43: 此行现在应该可以正常工作)
  a_mid_filt butlp a_mid, k_cutoff ; 4阶低通滤波器
  
  ; **【Vibe 映射 2】**
  ; 用"散度"控制频率调制
  ; 散度=0 -> 无调制, 散度=1 -> 强调制
  k_mod_amount = k_divergence_smooth * 10
  k_mod_rate = 3 + k_divergence_smooth * 7 ; 3-10Hz调制率
  k_mod_sig oscili k_mod_amount, k_mod_rate, gi_sine
  a_mid_mod = a_mid_filt * (1 + k_mod_sig * 0.2)
  
  ; 混合 Sub 和 Mid
  a_bass_mix = a_sub + (a_mid_mod * 0.8)

  ; **【Vibe 映射 3】**
  ; 用"亮度"控制贝斯的总音量，但保持基础音量
  k_bass_base_amp = 0.4  ; 基础音量，确保始终有声音
  k_bass_mod_amp = k_bright_smooth * 0.3  ; 受亮度调制的部分
  k_bass_amp = k_bass_base_amp + k_bass_mod_amp
  
  ; 应用连续性包络
  a_bass_out = a_bass_mix * k_bass_amp * k_contour
  
  ; 输出到混音总线
  out a_bass_out, a_bass_out
endin


; =======================================================
; 乐器 2: "失真电吉他和弦" (Instr 2)
; 由"运动"控制失真度，由"湍流强度"控制音量和调制
; 修改为连续发声模式，适应稀疏数据
; =======================================================
instr 2
  ; 平滑处理输入数据
  k_motion_smooth portk gk_motion, gkport_time
  k_turbulence_smooth portk gk_turbulence, gkport_time
  
  ; 连续发声逻辑：使用包络发生器确保声音连续
  ; 即使输入数据稀疏，也能保持基础声音
  k_contour linsegr 0, 0.2, 1, 0.7, 1, 0.2, 0 ; 慢速启动，保持，慢速衰减
  
  ; 1. 和弦发声 (Am7 和弦: A, C, E, G)
  ; 【【【 修复 2: saw -> vco2 】】】
  ; 基础音量加上受湍流强度控制的调制
  k_chord_base_amp = 0.1  ; 基础音量，确保始终有声音
  k_chord_mod_amp = k_turbulence_smooth * 0.1  ; 受湍流强度调制的部分
  k_chord_amp = k_chord_base_amp + k_chord_mod_amp
  
  a_g1 vco2 k_chord_amp, 220, 4, 0.5    ; A3
  a_g2 vco2 k_chord_amp, 261.63, 4, 0.5 ; C4
  a_g3 vco2 k_chord_amp, 329.63, 4, 0.5 ; E4
  a_g4 vco2 k_chord_amp, 392, 4, 0.5    ; G4
  
  a_chord_clean = (a_g1 + a_g2 + a_g3 + a_g4)
  
  ; 2. 失真效果器
  ; **【Vibe 映射 1】**
  ; 基础失真加上受运动控制的调制
  k_dist_base = 1.0  ; 基础失真度，确保始终有声音
  k_dist_mod = k_motion_smooth * 3  ; 受运动调制的失真度
  k_dist_pregain = k_dist_base + k_dist_mod
  
  a_chord_distort distort1 a_chord_clean, k_dist_pregain, 0.5, 0, 0
  
  ; **【Vibe 映射 2】**
  ; 用"湍流强度"控制音量和调制
  ; 基础音量加上受湍流强度控制的调制
  k_guitar_base_amp = 0.2  ; 基础音量，确保始终有声音
  k_guitar_mod_amp = k_turbulence_smooth * 0.3  ; 受湍流强度调制的部分
  k_guitar_amp = k_guitar_base_amp + k_guitar_mod_amp
  
  ; **【Vibe 映射 3】**
  ; 用"湍流强度"控制振幅调制，创造更动态的声音
  ; 基础调制加上受湍流强度控制的调制
  k_trem_base_rate = 2.0  ; 基础调制率
  k_trem_rate_mod = k_turbulence_smooth * 8  ; 受湍流强度调制的调制率
  k_trem_rate = k_trem_base_rate + k_trem_rate_mod  ; 2-10Hz调制率
  
  k_trem_base_depth = 0.05  ; 基础调制深度
  k_trem_depth_mod = k_turbulence_smooth * 0.25  ; 受湍流强度调制的调制深度
  k_trem_depth = k_trem_base_depth + k_trem_depth_mod  ; 0.05-0.3调制深度
  
  k_trem_sig oscili k_trem_depth, k_trem_rate, gi_sine
  a_guitar_mod = a_chord_distort * (1 + k_trem_sig)
  
  ; 应用连续性包络和音量控制
  a_guitar_out = a_guitar_mod * k_guitar_amp * k_contour
  
  ; 输出到混音总线
  out a_guitar_out, a_guitar_out
endin


; =======================================================
; 乐器 3: "总线混响" (Instr 3)
; 给声音增加一点空间感
; 修改为连续发声模式，适应稀疏数据
; =======================================================
instr 3
  ; 连续发声逻辑：使用包络发生器确保混响连续
  ; 即使输入数据稀疏，也能保持基础混响效果
  k_contour linsegr 0, 0.1, 1, 0.8, 1, 0.1, 0 ; 快速启动，保持，慢速衰减
  
  ; 【【【 修复 3: nin -> in 】】】
  a_in_L, a_in_R in ; 从内部总线(in)读取 instr 1 和 2 的声音
  
  ; 基础混响参数，确保始终有混响效果
  k_reverb_base_size = 0.7   ; 基础混响大小
  k_reverb_base_hf = 5000    ; 基础高频阻尼
  k_reverb_base_mix = 0.3    ; 基础混响混合度
  
  ; 混响参数受全局参数影响
  k_reverb_size = k_reverb_base_size + gk_brightness * 0.2
  k_reverb_hf = k_reverb_base_hf - gk_vorticity * 2000  ; 涡度越大，高频阻尼越低
  k_reverb_mix = k_reverb_base_mix + gk_divergence * 0.2
  
  ; 应用连续性包络
  k_reverb_size_final = k_reverb_size * k_contour
  k_reverb_mix_final = k_reverb_mix * k_contour
  
  ; 'reverbsc' 是一个高质量的立体声混响
  a_rev_L, a_rev_R reverbsc a_in_L, a_in_R, k_reverb_size_final, k_reverb_hf
  
  ; 混合干(Dry)信号和湿(Wet)信号
  a_final_L = a_in_L + a_rev_L * k_reverb_mix_final
  a_final_R = a_in_R + a_rev_R * k_reverb_mix_final
  
  ; 输出到声卡
  outs a_final_L, a_final_R
endin

</CsInstruments>
<CsScore>
; 启动乐器，从0秒开始，持续3600秒 (1小时)
i 1 0 3600  ; 启动"贝斯音墙"
i 2 0 3600  ; 启动"失真吉他"
i 3 0 3600  ; 启动"总线混响"
e
</CsScore>
</CsoundSynthesizer>