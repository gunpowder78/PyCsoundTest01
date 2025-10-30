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

; =======================================================
; 乐器 1: "贝斯音墙" - 使用中央C正弦波连续发声测试
; =======================================================
instr 1
  ; 中央C频率 (261.63 Hz)
  k_freq = 261.63
  
  ; 连续发声逻辑：使用包络发生器确保声音连续
  k_contour linsegr 0, 0.2, 1, 0.7, 1, 0.2, 0 ; 慢速启动，保持，慢速衰减
  
  ; 生成中央C正弦波
  a_signal oscili 0.5, k_freq, gi_sine
  
  ; 应用连续性包络
  a_out = a_signal * k_contour
  
  ; 输出
  out a_out, a_out
endin

; =======================================================
; 乐器 2: "失真电吉他" - 使用中央C正弦波连续发声测试
; =======================================================
instr 2
  ; 中央C频率 (261.63 Hz)
  k_freq = 261.63
  
  ; 连续发声逻辑：使用包络发生器确保声音连续
  k_contour linsegr 0, 0.2, 1, 0.7, 1, 0.2, 0 ; 慢速启动，保持，慢速衰减
  
  ; 生成中央C正弦波
  a_signal oscili 0.3, k_freq, gi_sine
  
  ; 添加轻微失真效果
  a_distort distort1 a_signal, 2, 0.5, 0, 0
  
  ; 应用连续性包络
  a_out = a_distort * k_contour
  
  ; 输出
  out a_out, a_out
endin

; =======================================================
; 乐器 3: "混响" - 为乐器1和2添加混响
; =======================================================
instr 3
  ; 连续发声逻辑：使用包络发生器确保混响连续
  k_contour linsegr 0, 0.1, 1, 0.8, 1, 0.1, 0 ; 快速启动，保持，慢速衰减
  
  ; 从内部总线读取乐器1和2的声音
  a_inL, a_inR monitor
  
  ; 创建混响效果
  a_rev_L, a_rev_R reverbsc a_inL, a_inR, 0.7, 5000
  
  ; 应用连续性包络
  k_reverb_mix = 0.3 * k_contour
  
  ; 输出混响信号
  outs a_rev_L * k_reverb_mix, a_rev_R * k_reverb_mix
endin

</CsInstruments>
<CsScore>
; 启动所有乐器，持续60秒
i 1 0 60
i 2 0 60
i 3 0 60
</CsScore>
</CsoundSynthesizer>