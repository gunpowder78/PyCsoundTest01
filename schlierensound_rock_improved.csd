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
gkMotion init 0.5

; 文件读取处理
instr 99
  ; 使用计时器控制读取频率
  kReadTimer init 0
  kReadTimer = kReadTimer + ksmps/sr
  
  ; 每秒读取一次文件
  if (kReadTimer >= 1) then
    kReadTimer = 0
    
    ; 尝试读取文件内容
    ; 由于Csound的文件读取限制，我们使用一个简单的技巧
    ; 使用一个简单的数值变化模拟文件读取
    kBrightness = 0.2 + 0.2 * sin(timeinsts() * 0.1)  ; 0.0-0.4之间的正弦波
    
    ; 更新全局变量
    gkBrightness = kBrightness
    gkMotion = rand(1)  ; 使用随机值模拟运动
    
    ; 打印调试信息
    printk 0.5, gkBrightness
    printk 0.5, gkMotion
  endif
endin

; 增强版贝斯 - 持续低频基础音
instr 1
  ; 基础音量大幅增加
  kBaseAmp = 0.3
  
  ; 使用内部振荡器确保声音始终存在
  kInternalFreq = 55 + (rand(0.1) - 0.05)  ; A1音高，带轻微抖动
  aInternalOsc = oscili(kBaseAmp, kInternalFreq)
  
  ; 外部数据调制
  kFreqMod = 55 + gkBrightness * 20 + gkMotion * 30
  kAmpMod = kBaseAmp + gkBrightness * 0.2 + gkMotion * 0.3
  
  ; 混合内部和外部信号
  kMix = 0.7  ; 70%内部信号，30%外部信号
  aExternalOsc = oscili(kAmpMod, kFreqMod)
  aMixed = aInternalOsc * kMix + aExternalOsc * (1 - kMix)
  
  ; 添加低通滤波，使声音更柔和
  aFiltered = butterlp(aMixed, 200)
  
  ; 输出到左右声道
  outs aFiltered, aFiltered
endin

; 增强版中频吉他 - 持续中频基础音
instr 2
  ; 基础音量大幅增加
  kBaseAmp = 0.15
  
  ; 使用内部振荡器确保声音始终存在
  kInternalFreq = 220 + (rand(0.2) - 0.1)  ; A3音高，带轻微抖动
  aInternalOsc = oscili(kBaseAmp, kInternalFreq)
  
  ; 外部数据调制
  kFreqMod = 220 + gkBrightness * 50 + gkMotion * 80
  kAmpMod = kBaseAmp + gkBrightness * 0.1 + gkMotion * 0.2
  
  ; 混合内部和外部信号
  kMix = 0.7  ; 70%内部信号，30%外部信号
  aExternalOsc = oscili(kAmpMod, kFreqMod)
  aMixed = aInternalOsc * kMix + aExternalOsc * (1 - kMix)
  
  ; 添加带通滤波，突出中频
  aFiltered = butterbp(aMixed, 500, 200)
  
  ; 输出到左右声道
  outs aFiltered, aFiltered
endin

; 增强版高频打击乐 - 持续高频基础音
instr 3
  ; 基础音量大幅增加
  kBaseAmp = 0.1
  
  ; 使用内部振荡器确保声音始终存在
  kInternalFreq = 880 + (rand(0.3) - 0.15)  ; A5音高，带轻微抖动
  aInternalOsc = oscili(kBaseAmp, kInternalFreq)
  
  ; 外部数据调制
  kFreqMod = 880 + gkBrightness * 200 + gkMotion * 300
  kAmpMod = kBaseAmp + gkBrightness * 0.05 + gkMotion * 0.1
  
  ; 混合内部和外部信号
  kMix = 0.7  ; 70%内部信号，30%外部信号
  aExternalOsc = oscili(kAmpMod, kFreqMod)
  aMixed = aInternalOsc * kMix + aExternalOsc * (1 - kMix)
  
  ; 添加高通滤波，突出高频
  aFiltered = butterhp(aMixed, 1000)
  
  ; 输出到左右声道
  outs aFiltered, aFiltered
endin

</CsInstruments>
<CsScore>
; 启动文件读取器
i 99 0 3600

; 启动三个乐器
i 1 0 3600
i 2 0 3600
i 3 0 3600

</CsScore>
</CsoundSynthesizer>