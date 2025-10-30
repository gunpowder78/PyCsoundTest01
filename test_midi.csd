<CsoundSynthesizer>
<CsOptions>
-odac -+rtaudio=portaudio -+rtmidi=virtualmidi -M0 -m0 -b1024 -B2048
</CsOptions>
<CsInstruments>
sr = 44100
ksmps = 64
nchnls = 2
0dbfs = 1

; 全局变量
gkBrightness init 0.5
gkMotion init 0.5

; MIDI接收器
instr 100
  ; 接收MIDI控制器数据
  kBrightness ctrl7 1, 1, 0, 1  ; 通道1，控制器1，范围0-1
  kMotion ctrl7 1, 2, 0, 1      ; 通道1，控制器2，范围0-1
  
  ; 更新全局变量
  gkBrightness = kBrightness
  gkMotion = kMotion
  
  ; 打印调试信息
  printk 0.5, kBrightness
  printk 0.5, kMotion
endin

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

</CsInstruments>
<CsScore>
; 启动MIDI接收器
i 100 0 3600

; 启动测试乐器
i 1 0 3600

</CsScore>
</CsoundSynthesizer>