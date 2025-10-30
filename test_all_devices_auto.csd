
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
