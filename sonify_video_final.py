#!/usr/bin/env python3
"""
最终的视频声化脚本，可以处理实际的视频数据并同时播放视频
"""

import time
import numpy as np
import subprocess
import threading
import os
import sys
import cv2

class VideoSonificationController:
    def __init__(self, csd_file, video_file=None):
        """初始化视频声化控制器"""
        self.csd_file = csd_file
        self.video_file = video_file
        self.csound_process = None
        self.video_capture = None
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
            
            # 如果有视频文件，打开视频
            if self.video_file and os.path.exists(self.video_file):
                self.video_capture = cv2.VideoCapture(self.video_file)
                if not self.video_capture.isOpened():
                    print(f"无法打开视频文件: {self.video_file}")
                    self.video_capture = None
                else:
                    print(f"已打开视频文件: {self.video_file}")
            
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
    
    def _extract_video_data(self):
        """从视频帧提取数据"""
        if not self.video_capture:
            return None, None
            
        ret, frame = self.video_capture.read()
        if not ret:
            # 重置视频到开始
            self.video_capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.video_capture.read()
            if not ret:
                return None, None
        
        # 转换为灰度图像
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # 计算亮度（平均灰度值）
        brightness = np.mean(gray) / 255.0
        
        # 计算运动（帧差异）
        # 这里简化处理，使用局部标准差作为运动指标
        motion = np.std(gray) / 255.0
        
        return brightness, motion, frame
    
    def _update_data_thread(self):
        """数据更新线程"""
        # 创建初始数据文件
        with open("sonify_data.txt", "w") as f:
            f.write("0.5\n")
        
        # 持续更新数据
        while self.running:
            # 尝试从视频提取数据
            result = self._extract_video_data()
            
            if result is None:
                # 如果没有视频或视频处理失败，使用模拟数据
                elapsed_time = time.time() - self.start_time
                
                # 亮度：使用多个正弦波叠加，模拟复杂变化
                brightness = 0.2 + 0.15 * np.sin(elapsed_time * 0.1) + 0.05 * np.sin(elapsed_time * 0.3)
                
                # 运动：使用噪声和低频振荡的组合
                motion = 0.5 + 0.3 * np.sin(elapsed_time * 0.05) + 0.2 * np.random.random()
                
                frame = None
            else:
                brightness, motion, frame = result
            
            # 确保值在合理范围内
            brightness = max(0.0, min(1.0, brightness))
            motion = max(0.0, min(1.0, motion))
            
            # 更新数据文件
            with open("sonify_data.txt", "w") as f:
                f.write(f"{brightness}\n")
            
            # 打印调试信息
            print(f"更新数据: 亮度={brightness:.3f}, 运动={motion:.3f}")
            
            # 显示视频帧
            if frame is not None:
                # 在帧上添加数据信息
                info_text = f"Brightness: {brightness:.3f}, Motion: {motion:.3f}"
                cv2.putText(frame, info_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                           0.7, (0, 255, 0), 2)
                
                # 显示帧
                cv2.imshow('Schlieren Video Sonification', frame)
                
                # 检查按键
                key = cv2.waitKey(1) & 0xFF
                if key == 27 or key == ord('q'):  # ESC或q键退出
                    self.running = False
                    break
            
            # 等待一段时间
            time.sleep(0.05)  # 约20fps
    
    def stop(self):
        """停止声化系统"""
        if self.running:
            self.running = False
            
            if self.csound_process:
                self.csound_process.terminate()
                self.csound_process.wait()
                print("Csound引擎已停止")
            
            if self.video_capture:
                self.video_capture.release()
                print("视频已释放")
            
            # 关闭所有OpenCV窗口
            cv2.destroyAllWindows()
            print("视频窗口已关闭")
            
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
    print("开始最终声化系统测试...")
    print("按Ctrl+C或按q/ESC键停止程序")
    
    # 检查是否有视频文件
    video_file = "wind004.mp4"  # 默认视频文件
    if not os.path.exists(video_file):
        print(f"未找到视频文件: {video_file}")
        print("将使用模拟数据")
        video_file = None
    else:
        print(f"找到视频文件: {video_file}")
    
    # 初始化声化控制器
    controller = VideoSonificationController("schlierensound_rock_improved.csd", video_file)
    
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