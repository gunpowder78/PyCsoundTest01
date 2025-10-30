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
gkBrightnessTarget init 0.5
gkMotionTarget init 0.5

; 文件读取处理
instr 99
  ; 使用不同的方法读取文件
  ; 尝试使用filelen和readk
  kFileLength filelen "sonify_data.txt"
  printk 0, kFileLength
  
  ; 如果文件存在且不为空
  if (kFileLength > 0) then
    ; 读取文件的第一行
    kFileLine readk "sonify_data.txt", 1, 0
    
    ; 解析数据（格式：brightness,motion）
    if (kFileLine != -1) then
      ; 假设文件中的格式是 "brightness,motion"
      ; 这里简化处理，只取第一部分作为亮度
      gkBrightnessTarget = kFileLine
      gkMotionTarget = kFileLine  ; 简化处理，使用相同的值
      
      ; 打印调试信息
      printk 0, kFileLine
      printk 0, gkBrightnessTarget
      printk 0, gkMotionTarget
    endif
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
  
  ; 输出到左右声道
  outs aFiltered, aFiltered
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
  
  ; 输出到左右声道
  outs aFiltered, aFiltered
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