#!/usr/bin/env python3
"""
改进的声化脚本，同时运行Csound并更新数据文件
使用更复杂的数据生成算法
"""

import time
import numpy as np
import subprocess
import threading
import os
import sys

class SonificationController:
    def __init__(self, csd_file):
        """初始化声化控制器"""
        self.csd_file = csd_file
        self.csound_process = None
        self.running = False
        self.data_thread = None
        self.start_time = time.time()
        
    def start(self):
        """启动声化系统"""
        try:
            # 启动Csound
            self.csound_process = subprocess.Popen(
                ["csound", "-odac", self.csd_file],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True,
                encoding='utf-8',
                errors='ignore'
            )
            
            self.running = True
            print("Csound引擎已启动")
            
            # 启动数据更新线程
            self.data_thread = threading.Thread(target=self._update_data_thread)
            self.data_thread.daemon = True
            self.data_thread.start()
            
            # 启动输出监控线程
            output_thread = threading.Thread(target=self._monitor_output)
            output_thread.daemon = True
            output_thread.start()
            
            return True
                
        except Exception as e:
            print(f"启动声化系统时出错: {e}")
            return False
    
    def _monitor_output(self):
        """监控Csound输出"""
        while self.running and self.csound_process:
            line = self.csound_process.stdout.readline()
            if line:
                try:
                    print(line.strip())
                except UnicodeEncodeError:
                    # 忽略编码错误
                    pass
            else:
                break
    
    def _update_data_thread(self):
        """数据更新线程"""
        # 创建初始数据文件
        with open("sonify_data.txt", "w") as f:
            f.write("0.5\n")
        
        # 持续更新数据
        while self.running:
            # 计算经过的时间
            elapsed_time = time.time() - self.start_time
            
            # 生成更复杂的模拟数据
            # 亮度：使用多个正弦波叠加，模拟复杂变化
            brightness = 0.2 + 0.15 * np.sin(elapsed_time * 0.1) + 0.05 * np.sin(elapsed_time * 0.3)
            
            # 运动：使用噪声和低频振荡的组合
            motion = 0.5 + 0.3 * np.sin(elapsed_time * 0.05) + 0.2 * np.random.random()
            
            # 确保值在合理范围内
            brightness = max(0.0, min(1.0, brightness))
            motion = max(0.0, min(1.0, motion))
            
            # 更新数据文件
            with open("sonify_data.txt", "w") as f:
                f.write(f"{brightness}\n")
            
            # 打印调试信息
            print(f"更新数据: 亮度={brightness:.3f}, 运动={motion:.3f}")
            
            # 等待一段时间
            time.sleep(1)
    
    def stop(self):
        """停止声化系统"""
        if self.running:
            self.running = False
            
            if self.csound_process:
                self.csound_process.terminate()
                self.csound_process.wait()
                print("Csound引擎已停止")
            
            if self.data_thread and self.data_thread.is_alive():
                self.data_thread.join(timeout=1)
    
    def wait(self):
        """等待用户输入停止"""
        try:
            while self.running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n用户中断，正在退出...")
            self.stop()

def main():
    print("开始改进的声化系统测试...")
    print("按Ctrl+C停止程序")
    
    # 初始化声化控制器
    controller = SonificationController("schlierensound_rock_improved.csd")
    
    # 启动声化系统
    if not controller.start():
        print("无法启动声化系统，退出程序")
        return
    
    # 等待用户停止
    controller.wait()
    
    # 清理资源
    controller.stop()
    print("程序已退出")

if __name__ == "__main__":
    main()