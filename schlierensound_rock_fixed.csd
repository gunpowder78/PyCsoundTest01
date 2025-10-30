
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
