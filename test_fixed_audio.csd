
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
