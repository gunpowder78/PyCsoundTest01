<CsoundSynthesizer>
<CsOptions>
-odac -+rtaudio=portaudio -+rtmidi=null --output-device=17 -M0 -m0 -b1024 -B2048 --osc-rcv=50002
</CsOptions>
<CsInstruments>
sr = 44100
ksmps = 64
nchnls = 2
0dbfs = 1

; 全局变量
gkBrightness init 0.5
gkMotion init 0.5
gkBrightnessTarget init 0.5
gkMotionTarget init 0.5

; OSC接收处理
instr 99
  ; 接收亮度值
  kBrightness osclisten "/brightness", "f"
  if (kBrightness != -1) then
    gkBrightnessTarget = kBrightness
  endif
  
  ; 接收运动值
  kMotion osclisten "/motion", "f"
  if (kMotion != -1) then
    gkMotionTarget = kMotion
  endif
  
  ; 平滑过渡
  gkBrightness = gkBrightness * 0.9 + gkBrightnessTarget * 0.1
  gkMotion = gkMotion * 0.9 + gkMotionTarget * 0.1
endin

; 增强版贝斯 - 持续低频基础音
instr 1
  ; 基础音量大幅增加
  kBaseAmp = 0.3
  
  ; 使用内部振荡器确保声音始终存在
  kInternalFreq = 55 + jitter(5, 0.1)  ; A1音高，带轻微抖动
  aInternalOsc = oscili(kBaseAmp, kInternalFreq)
  
  ; 外部数据调制
  kFreqMod = expseg(55, 10, 55 + gkBrightness * 20, 10, 55 + gkMotion * 30)
  kAmpMod = kBaseAmp + gkBrightness * 0.2 + gkMotion * 0.3
  
  ; 混合内部和外部信号
  kMix = 0.7  ; 70%内部信号，30%外部信号
  aExternalOsc = oscili(kAmpMod, kFreqMod)
  aMixed = aInternalOsc * kMix + aExternalOsc * (1 - kMix)
  
  ; 添加低通滤波，使声音更柔和
  aFiltered = butterlp(aMixed, 200)
  
  ; 添加轻微的包络
  kEnv = linseg(0, 0.1, 1, 0.8, 1, 0.1, 0)
  aOutput = aFiltered * kEnv
  
  ; 输出到左右声道
  outs aOutput, aOutput
endin

; 增强版中频吉他 - 持续中频基础音
instr 2
  ; 基础音量大幅增加
  kBaseAmp = 0.15
  
  ; 使用内部振荡器确保声音始终存在
  kInternalFreq = 220 + jitter(10, 0.2)  ; A3音高，带轻微抖动
  aInternalOsc = oscili(kBaseAmp, kInternalFreq)
  
  ; 外部数据调制
  kFreqMod = expseg(220, 10, 220 + gkBrightness * 50, 10, 220 + gkMotion * 80)
  kAmpMod = kBaseAmp + gkBrightness * 0.1 + gkMotion * 0.2
  
  ; 混合内部和外部信号
  kMix = 0.7  ; 70%内部信号，30%外部信号
  aExternalOsc = oscili(kAmpMod, kFreqMod)
  aMixed = aInternalOsc * kMix + aExternalOsc * (1 - kMix)
  
  ; 添加带通滤波，突出中频
  aFiltered = butterbp(aMixed, 500, 200)
  
  ; 添加轻微的包络
  kEnv = linseg(0, 0.1, 1, 0.8, 1, 0.1, 0)
  aOutput = aFiltered * kEnv
  
  ; 输出到左右声道
  outs aOutput, aOutput
endin

; 增强版高频打击乐 - 持续高频基础音
instr 3
  ; 基础音量大幅增加
  kBaseAmp = 0.1
  
  ; 使用内部振荡器确保声音始终存在
  kInternalFreq = 880 + jitter(20, 0.3)  ; A5音高，带轻微抖动
  aInternalOsc = oscili(kBaseAmp, kInternalFreq)
  
  ; 外部数据调制
  kFreqMod = expseg(880, 10, 880 + gkBrightness * 200, 10, 880 + gkMotion * 300)
  kAmpMod = kBaseAmp + gkBrightness * 0.05 + gkMotion * 0.1
  
  ; 混合内部和外部信号
  kMix = 0.7  ; 70%内部信号，30%外部信号
  aExternalOsc = oscili(kAmpMod, kFreqMod)
  aMixed = aInternalOsc * kMix + aExternalOsc * (1 - kMix)
  
  ; 添加高通滤波，突出高频
  aFiltered = butterhp(aMixed, 1000)
  
  ; 添加轻微的包络
  kEnv = linseg(0, 0.1, 1, 0.8, 1, 0.1, 0)
  aOutput = aFiltered * kEnv
  
  ; 输出到左右声道
  outs aOutput, aOutput
endin

; 混响效果
instr 10
  aL, aR init 0
  aL, aR reverbsc aL, aR, 0.8, 10000, 1, 0, 0
  outs aL, aR
endin
</CsInstruments>
<CsScore>
; 启动OSC接收器
i 99 0 3600

; 启动三个乐器
i 1 0 3600
i 2 0 3600
i 3 0 3600

; 混响效果
i 10 0 3600

</CsScore>
</CsoundSynthesizer>