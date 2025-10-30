#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修复后的schlierensound_rock.csd的声音连续性
"""

import ctypes
import time
import numpy as np
import sys
import os

# 添加Csound的Python库路径
csound_path = r"C:\Program Files\Csound6_x64\bin"
if csound_path not in sys.path:
    sys.path.append(csound_path)

try:
    import csnd6
except ImportError:
    print("错误: 无法导入csnd6模块，请确保Csound已正确安装")
    sys.exit(1)

class CsoundPlayer:
    """Csound播放器封装类"""
    
    def __init__(self, csd_file):
        """初始化Csound引擎"""
        self.csound = csnd6.Csound()
        self.csound.Compile(csd_file, 0, None)
        self.csound.Start()
        self.running = True
        
    def set_channel(self, channel_name, value):
        """设置控制通道的值"""
        self.csound.SetChannel(channel_name, value)
        
    def render_audio(self):
        """渲染音频块"""
        self.csound.PerformKsmps()
        
    def cleanup(self):
        """清理资源"""
        self.running = False
        self.csound.Stop()
        self.csound.Cleanup()
        self.csound.Reset()

def test_continuous_sound():
    """测试连续声音"""
    print("测试修复后的schlierensound_rock.csd的声音连续性...")
    
    # 初始化Csound
    csd_file = "schlierensound_rock.csd"
    player = CsoundPlayer(csd_file)
    
    try:
        # 模拟数据变化，包括0值情况
        test_values = [
            (0.5, 0.5),  # 中间值
            (0.0, 0.0),  # 零值 - 测试修复效果
            (0.8, 0.2),  # 高亮度，低运动
            (0.2, 0.8),  # 低亮度，高运动
            (0.0, 1.0),  # 零亮度，高运动
            (1.0, 0.0),  # 高亮度，零运动
        ]
        
        start_time = time.time()
        test_index = 0
        
        print("开始测试，每个值持续5秒...")
        print("即使在数据为0的情况下，声音也应该保持连续...")
        
        while time.time() - start_time < 30:  # 测试30秒
            # 每5秒更换一次测试值
            if int(time.time() - start_time) % 5 == 0 and test_index < len(test_values):
                brightness, motion = test_values[test_index]
                player.set_channel("k_brightness", brightness)
                player.set_channel("k_motion", motion)
                print(f"设置值: 亮度={brightness}, 运动={motion}")
                test_index += 1
                time.sleep(0.1)  # 避免重复设置
            
            # 渲染音频
            player.render_audio()
            
    except KeyboardInterrupt:
        print("\n测试被用户中断")
    finally:
        player.cleanup()
        print("测试完成")

if __name__ == "__main__":
    test_continuous_sound()