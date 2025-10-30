<CsoundSynthesizer>
<CsOptions>
-odac -d -m0
</CsOptions>
<CsInstruments>
sr = 44100
ksmps = 64
nchnls = 2
0dbfs = 1

; 初始化函数表
gi_sine ftgen 0, 0, 4096, 10, 1  ; 正弦波

; 全局变量
gk_brightness init 0.5
gk_vorticity init 0.5
gk_divergence init 0.5
gk_motion init 0.5
gk_turbulence init 0.5
gkport_time init 0.1

; =======================================================
; 乐器 1: "贝斯音墙" - 使用中央C正弦波连续驱动
; =======================================================
instr 1
  ; 平滑处理输入数据
  k_brightness_smooth portk gk_brightness, gkport_time
  k_vorticity_smooth portk gk_vorticity, gkport_time
  k_divergence_smooth portk gk_divergence, gkport_time
  
  ; 连续发声逻辑：使用包络发生器确保声音连续
  k_contour linsegr 0, 0.2, 1, 0.7, 1, 0.2, 0 ; 慢速启动，保持，慢速衰减
  
  ; Sub Bass (A2, 110 Hz)
  k_sub_freq = 110
  k_sub_amp = 0.3 + k_brightness_smooth * 0.4  ; 基础音量 + 亮度调制
  a_sub oscili k_sub_amp, k_sub_freq, gi_sine
  
  ; Mid Bass (E2, 82.4 Hz)
  k_mid_freq = 82.4
  k_mid_amp = 0.5 + k_brightness_smooth * 0.3  ; 基础音量 + 亮度调制
  a_mid oscili k_mid_amp, k_mid_freq, gi_sine
  
  ; 混合贝斯信号
  a_bass_mix = (a_sub + a_mid) * 0.5
  
  ; 低通滤波器 - 受涡度控制
  k_cutoff_base = 100  ; 基础截止频率
  k_cutoff_mod = k_vorticity_smooth * 400  ; 涡度调制
  k_cutoff = k_cutoff_base + k_cutoff_mod
  a_bass_filtered butterlp a_bass_mix, k_cutoff
  
  ; 振幅调制 - 受散度控制
  k_mod_rate = 2 + k_divergence_smooth * 8  ; 2-10Hz调制率
  k_mod_depth = 0.1 + k_divergence_smooth * 0.2  ; 0.1-0.3调制深度
  k_mod_sig oscili k_mod_depth, k_mod_rate, gi_sine
  a_bass_mod = a_bass_filtered * (1 + k_mod_sig)
  
  ; 总音量控制 - 基础音量 + 亮度调制
  k_master_base_amp = 0.4  ; 基础音量
  k_master_mod_amp = k_brightness_smooth * 0.3  ; 受亮度调制的部分
  k_master_amp = k_master_base_amp + k_master_mod_amp
  
  ; 应用连续性包络和音量控制
  a_bass_out = a_bass_mod * k_master_amp * k_contour
  
  ; 输出到混音总线
  out a_bass_out, a_bass_out
endin

; =======================================================
; 乐器 2: "失真电吉他和弦" - 使用中央C正弦波连续驱动
; =======================================================
instr 2
  ; 平滑处理输入数据
  k_motion_smooth portk gk_motion, gkport_time
  k_turbulence_smooth portk gk_turbulence, gkport_time
  
  ; 连续发声逻辑：使用包络发生器确保声音连续
  k_contour linsegr 0, 0.2, 1, 0.7, 1, 0.2, 0 ; 慢速启动，保持，慢速衰减
  
  ; 1. 和弦发声 (Am7 和弦: A, C, E, G)
  ; 基础音量加上受湍流强度控制的调制
  k_chord_base_amp = 0.1  ; 基础音量，确保始终有声音
  k_chord_mod_amp = k_turbulence_smooth * 0.1  ; 受湍流强度调制的部分
  k_chord_amp = k_chord_base_amp + k_chord_mod_amp
  
  a_g1 oscili k_chord_amp, 220, gi_sine    ; A3
  a_g2 oscili k_chord_amp, 261.63, gi_sine ; C4 (中央C)
  a_g3 oscili k_chord_amp, 329.63, gi_sine ; E4
  a_g4 oscili k_chord_amp, 392, gi_sine    ; G4
  
  a_chord_clean = (a_g1 + a_g2 + a_g3 + a_g4)
  
  ; 2. 简单失真效果器
  ; 基础失真加上受运动控制的调制
  k_dist_base = 1.0  ; 基础失真度，确保始终有声音
  k_dist_mod = k_motion_smooth * 3  ; 受运动调制的失真度
  k_dist_pregain = k_dist_base + k_dist_mod
  
  ; 简单失真实现
  a_chord_distort = tanh(a_chord_clean * k_dist_pregain)
  
  ; 3. 振幅调制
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
  k_guitar_base_amp = 0.2  ; 基础音量，确保始终有声音
  k_guitar_mod_amp = k_turbulence_smooth * 0.3  ; 受湍流强度调制的部分
  k_guitar_amp = k_guitar_base_amp + k_guitar_mod_amp
  
  a_guitar_out = a_guitar_mod * k_guitar_amp * k_contour
  
  ; 输出到混音总线
  out a_guitar_out, a_guitar_out
endin

; =======================================================
; 乐器 3: "总线混响" - 为乐器1和2添加混响
; =======================================================
instr 3
  ; 连续发声逻辑：使用包络发生器确保混响连续
  k_contour linsegr 0, 0.1, 1, 0.8, 1, 0.1, 0 ; 快速启动，保持，慢速衰减
  
  ; 从内部总线读取乐器1和2的声音
  a_inL, a_inR monitor
  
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
  
  ; 创建混响效果
  a_rev_L, a_rev_R reverbsc a_inL, a_inR, k_reverb_size_final, k_reverb_hf
  
  ; 输出混响信号
  outs a_rev_L * k_reverb_mix_final, a_rev_R * k_reverb_mix_final
endin

; =======================================================
; 乐器 4: 数据更新器 - 模拟数据更新
; =======================================================
instr 4
  ; 模拟数据变化
  k_time timeinsts
  
  ; 创建缓慢变化的数据，模拟流场数据
  gk_brightness = 0.5 + 0.3 * sin(k_time * 0.1)
  gk_vorticity = 0.5 + 0.3 * sin(k_time * 0.15 + 0.5)
  gk_divergence = 0.5 + 0.3 * sin(k_time * 0.2 + 1.0)
  gk_motion = 0.5 + 0.3 * sin(k_time * 0.12 + 1.5)
  gk_turbulence = 0.5 + 0.3 * sin(k_time * 0.18 + 2.0)
  
  ; 每0.1秒更新一次
  kmetro metro 10
  if (kmetro == 1) then
    ; 打印当前值，用于调试
    printk2 gk_brightness
    printk2 gk_vorticity
    printk2 gk_divergence
    printk2 gk_motion
    printk2 gk_turbulence
    printk 0.1
  endif
endin

</CsInstruments>
<CsScore>
; 启动所有乐器，持续60秒
i 1 0 60  ; 贝斯音墙
i 2 0 60  ; 失真电吉他
i 3 0 60  ; 混响
i 4 0 60  ; 数据更新器
</CsScore>
</CsoundSynthesizer>