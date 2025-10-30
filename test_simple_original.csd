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
gkport_time init 0.1

; =======================================================
; 乐器 1: "贝斯音墙" - 使用中央C正弦波连续驱动
; =======================================================
instr 1
  ; 平滑处理输入数据
  k_brightness_smooth portk gk_brightness, gkport_time
  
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
  
  ; 低通滤波器
  k_cutoff = 200
  a_bass_filtered butterlp a_bass_mix, k_cutoff
  
  ; 振幅调制
  k_mod_rate = 5
  k_mod_depth = 0.2
  k_mod_sig oscili k_mod_depth, k_mod_rate, gi_sine
  a_bass_mod = a_bass_filtered * (1 + k_mod_sig)
  
  ; 总音量控制
  k_master_amp = 0.7
  
  ; 应用连续性包络和音量控制
  a_bass_out = a_bass_mod * k_master_amp * k_contour
  
  ; 输出
  out a_bass_out, a_bass_out
endin

; =======================================================
; 乐器 2: 数据更新器 - 模拟数据更新
; =======================================================
instr 2
  ; 模拟数据变化
  k_time timeinsts
  
  ; 创建缓慢变化的数据，模拟流场数据
  gk_brightness = 0.5 + 0.3 * sin(k_time * 0.1)
  
  ; 每0.1秒更新一次
  kmetro metro 10
  if (kmetro == 1) then
    ; 打印当前值，用于调试
    printk 0.1, gk_brightness
  endif
endin

</CsInstruments>
<CsScore>
; 启动乐器，持续30秒
i 1 0 30  ; 贝斯音墙
i 2 0 30  ; 数据更新器
</CsScore>
</CsoundSynthesizer>