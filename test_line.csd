<CsoundSynthesizer>
<CsOptions>
-odac -+rtaudio=portaudio -+rtmidi=null -M0 -m0 -b1024 -B2048
</CsOptions>
<CsInstruments>
sr = 44100
ksmps = 64
nchnls = 2
0dbfs = 1

; 全局变量
gkBrightness init 0.5

; 简单测试乐器 - 根据亮度变化音高
instr 1
  ; 基础音量
  kBaseAmp = 0.3
  
  ; 根据亮度计算音高 (亮度值范围大约是0.0-1.0)
  ; 将亮度映射到100-1100Hz的范围
  kFreq = 100 + gkBrightness * 1000
  
  ; 生成正弦波
  aOsc = oscili(kBaseAmp, kFreq)
  
  ; 输出到左右声道
  outs aOsc, aOsc
endin

; 控制乐器 - 改变亮度值
instr 2
  ; 使用线性插值改变亮度值
  kBrightness line 0.2, p3, 0.4
  
  ; 更新全局变量
  gkBrightness = kBrightness
  
  ; 打印调试信息
  printk 0.5, gkBrightness
endin

</CsInstruments>
<CsScore>
; 启动测试乐器
i 1 0 3600

; 启动控制乐器，每5秒改变一次亮度值
i 2 0 5
i 2 5 5
i 2 10 5
i 2 15 5
i 2 20 5
i 2 25 5

</CsScore>
</CsoundSynthesizer>