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

; 文件读取器
instr 99
  ; 使用计时器控制读取频率
  kReadTimer init 0
  kReadTimer = kReadTimer + ksmps/sr
  
  ; 每秒读取一次文件
  if (kReadTimer >= 1) then
    kReadTimer = 0
    
    ; 读取文件
    kFileLine readk "sonify_data.txt"
    
    ; 简单解析 - 假设文件格式为 "brightness,motion"
    ; 使用字符串操作提取亮度值
    SFileLine sprintf "%s", kFileLine
    kBrightness strtod SFileLine
    
    ; 更新全局变量
    gkBrightness = kBrightness
    
    ; 打印调试信息
    printk 0.5, gkBrightness
  endif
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
; 启动文件读取器
i 99 0 3600

; 启动测试乐器
i 1 0 3600

</CsScore>
</CsoundSynthesizer>