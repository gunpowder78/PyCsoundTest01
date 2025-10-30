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
; 简单测试：中央C正弦波连续发声
; =======================================================
instr 1
  ; 中央C频率 (261.63 Hz)
  k_freq = 261.63
  
  ; 生成中央C正弦波
  a_signal oscili 0.5, k_freq, gi_sine
  
  ; 输出
  out a_signal, a_signal
endin

</CsInstruments>
<CsScore>
; 启动乐器，持续30秒
i 1 0 30
</CsScore>
</CsoundSynthesizer>