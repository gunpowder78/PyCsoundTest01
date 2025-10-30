#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
改进版声化脚本 - 同时播放视频和音频
使用修复后的schlierensound_rock.csd文件，确保声音连续
"""

import cv2
import numpy as np
import time
import threading
import queue
import sys
import os

# 添加Csound的Python库路径
csound_path = r"C:\Program Files\Csound6_x64\bin"
if csound_path not in sys.path:
    sys.path.append(csound_path)

try:
    import ctcsound
except ImportError:
    print("错误: 无法导入ctcsound模块，请确保Csound已正确安装")
    sys.exit(1)

# --- 1. 数据处理辅助函数 ---

def normalize_data(value, min_val, max_val, clip=True):
    """将数据归一化到 0-1 范围"""
    if max_val == min_val:
        return 0.0
    norm = (value - min_val) / (max_val - min_val)
    if clip:
        return np.clip(norm, 0, 1)
    return norm

# --- 2. Csound 引擎封装 ---

class CsoundPlayer:
    def __init__(self, csd_file, device_id=None):
        """
        初始化Csound播放器
        
        参数:
            csd_file: CSD文件路径
            device_id: 音频设备ID (例如: 16 表示 dac16)
        """
        self.cs = ctcsound.Csound()
        self.is_playing = False
        
        try:
            # 设置设备选项
            if device_id is not None:
                device_option = f"-odac{device_id}"
                self.cs.setOption(device_option)
            
            # 编译CSD文件
            ret = self.cs.compileCsd(csd_file)
            
            if ret == ctcsound.CSOUND_SUCCESS:
                # 启动Csound
                self.cs.start()
                self.is_playing = True
                if device_id is not None:
                    print(f"Csound编译成功，使用设备ID: {device_id}")
                else:
                    print("Csound编译成功，使用默认音频设备")
            else:
                print("Csound编译失败")
                self.cs.cleanup()
                
        except Exception as e:
            print(f"Csound初始化错误: {e}")
            self.cs.cleanup()
            
    def set_channel(self, channel_name, value):
        """向 Csound 发送控制数据"""
        if self.is_playing:
            self.cs.setControlChannel(channel_name, float(value))
            
    def render_audio(self):
        """渲染一个 ksmps 大小的音频块"""
        if self.is_playing:
            ret = self.cs.performKsmps()
            return ret == ctcsound.CSOUND_SUCCESS
        return False

    def cleanup(self):
        """停止并清理 Csound 实例"""
        if self.is_playing:
            self.cs.stop()
            self.cs.cleanup()
            print("Csound 引擎已停止。")
            self.is_playing = False

# --- 3. 视频播放器类 ---

class VideoPlayer:
    def __init__(self, video_path):
        """初始化视频播放器"""
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        self.is_playing = False
        self.current_frame = None
        self.frame_count = 0
        
        if not self.cap.isOpened():
            print(f"错误: 无法打开视频文件 {video_path}")
            return
            
        # 获取视频信息
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"视频信息: {self.width}x{self.height}, {self.fps} FPS, {self.total_frames} 帧")
        
        # 读取第一帧
        ret, frame = self.cap.read()
        if ret:
            self.current_frame = frame
            self.is_playing = True
        else:
            print("错误: 无法读取第一帧")
            
    def get_next_frame(self):
        """获取下一帧"""
        if self.is_playing:
            ret, frame = self.cap.read()
            if ret:
                self.current_frame = frame
                self.frame_count += 1
                return True
            else:
                print("视频播放结束")
                self.is_playing = False
                return False
        return False
        
    def release(self):
        """释放视频资源"""
        if self.cap.isOpened():
            self.cap.release()

# --- 4. 主声化逻辑 ---

def sonify_schlieren_video(video_path, csd_path, device_id=None):
    """声化纹影视频，同时播放视频和音频"""
    
    # --- A. 初始化 ---
    
    print("正在初始化声化系统...")
    
    # 初始化Csound播放器
    print("正在加载 Csound...")
    player = CsoundPlayer(csd_path, device_id)
    if not player.is_playing:
        print("Csound初始化失败，退出程序")
        return
    
    # 初始化视频播放器
    print(f"正在加载视频: {video_path}...")
    video_player = VideoPlayer(video_path)
    if not video_player.is_playing:
        print("视频初始化失败，退出程序")
        player.cleanup()
        return
    
    # 读取第一帧用于光流计算
    prev_frame = video_player.current_frame.copy()
    prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
    
    print("\n--- 开始实时声化 (按 'q' 退出) ---")
    
    # 初始化流体特征的历史值，用于时间平滑
    prev_motion = 0
    prev_vorticity = 0
    prev_divergence = 0
    prev_turbulence = 0
    
    # 平滑系数 (0-1)，越大表示越平滑
    smoothing_factor = 0.7
    
    # --- B. 实时处理循环 ---
    try:
        while player.is_playing and video_player.is_playing:
            # 1. 渲染 Csound 音频 (关键!)
            if not player.render_audio():
                print("Csound渲染失败，退出程序")
                break

            # 2. 获取视频帧
            if not video_player.get_next_frame():
                print("视频播放结束")
                break
                
            frame = video_player.current_frame.copy()
            
            # 每30帧打印一次进度
            if video_player.frame_count % 30 == 0:
                progress = (video_player.frame_count / video_player.total_frames) * 100
                print(f"处理进度: {video_player.frame_count}/{video_player.total_frames} ({progress:.1f}%)")

            # 3. 视觉数据解析
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # 获取视频帧的尺寸
            height, width = gray.shape
            
            # 定义中间圆形区域 (直径400像素)
            center_x, center_y = width // 2, height // 2
            radius = 200  # 半径200像素，直径400像素
            
            # 创建圆形掩码
            mask = np.zeros((height, width), dtype=np.uint8)
            cv2.circle(mask, (center_x, center_y), radius, 255, -1)
            
            # 应用掩码，只保留圆形区域
            masked_gray = cv2.bitwise_and(gray, gray, mask=mask)
            
            # a) 计算圆形区域的亮度
            circle_pixels = masked_gray[mask > 0]
            if len(circle_pixels) > 0:
                brightness_val = np.mean(circle_pixels)
            else:
                brightness_val = 0
            
            # b) 计算圆形区域的运动特征 - 密集光流
            # 调整光流参数以更好地适应气流纹影图像
            flow = cv2.calcOpticalFlowFarneback(prev_gray, gray, None, 
                                              0.3,    # pyr_scale
                                              1,      # levels
                                              25,     # winsize
                                              8,      # iterations
                                              9,      # poly_n
                                              1.8,    # poly_sigma
                                              0)      # flags
            
            # 对光流结果进行空间平滑，减少噪声
            flow_smoothed = np.zeros_like(flow)
            flow_smoothed[:, :, 0] = cv2.GaussianBlur(flow[:, :, 0], (5, 5), 1.0)
            flow_smoothed[:, :, 1] = cv2.GaussianBlur(flow[:, :, 1], (5, 5), 1.0)
            flow = flow_smoothed
            
            # 提取圆形区域内的光流
            circle_flow_u = flow[..., 0][mask > 0]  # x方向速度
            circle_flow_v = flow[..., 1][mask > 0]  # y方向速度
            
            # 计算流体特征
            if len(circle_flow_u) > 0:
                # 1. 平均运动速度
                current_motion = np.mean(np.sqrt(circle_flow_u**2 + circle_flow_v**2))
                
                # 2. 涡度 (Vorticity) - 旋转程度
                dy, dx = np.gradient(gray)
                dy_circle = dy[mask > 0]
                dx_circle = dx[mask > 0]
                current_vorticity = np.mean(np.abs(circle_flow_u * dy_circle - circle_flow_v * dx_circle))
                
                # 3. 散度 (Divergence) - 扩散程度
                current_divergence = np.mean(np.abs(circle_flow_u * dx_circle + circle_flow_v * dy_circle))
                
                # 4. 湍流强度 (Turbulence) - 速度变化的标准差
                current_turbulence = np.std(np.sqrt(circle_flow_u**2 + circle_flow_v**2))
            else:
                current_motion = 0
                current_vorticity = 0
                current_divergence = 0
                current_turbulence = 0
            
            # 应用时间平滑，减少噪声影响
            motion_val = smoothing_factor * prev_motion + (1 - smoothing_factor) * current_motion
            vorticity_val = smoothing_factor * prev_vorticity + (1 - smoothing_factor) * current_vorticity
            divergence_val = smoothing_factor * prev_divergence + (1 - smoothing_factor) * current_divergence
            turbulence_val = smoothing_factor * prev_turbulence + (1 - smoothing_factor) * current_turbulence
            
            # 更新历史值
            prev_motion = motion_val
            prev_vorticity = vorticity_val
            prev_divergence = divergence_val
            prev_turbulence = turbulence_val
            
            # 更新上一帧
            prev_gray = gray

            # 4. 数据映射 (Mapping)
            # 将原始数据归一化到 Csound 乐器期望的 0-1 范围
            norm_brightness = normalize_data(brightness_val, 0, 255)
            norm_motion = normalize_data(motion_val, 0, 0.5)  # 调整运动范围
            norm_vorticity = normalize_data(vorticity_val, 0, 1.0)  # 调整涡度范围
            norm_divergence = normalize_data(divergence_val, 0, 1.0)  # 调整散度范围
            norm_turbulence = normalize_data(turbulence_val, 0, 0.2)  # 调整湍流强度范围
            
            # 5. 发送数据到 Csound
            player.set_channel("k_brightness", norm_brightness)
            player.set_channel("k_motion", norm_motion)
            player.set_channel("k_vorticity", norm_vorticity)
            player.set_channel("k_divergence", norm_divergence)
            player.set_channel("k_turbulence", norm_turbulence)
            
            # 6. 流场可视化
            # 创建流场可视化图像
            flow_vis = frame.copy()
            
            # 在圆形区域内绘制流场箭头
            step = 18  # 减少箭头间隔，增加可视化元素密度
            for y in range(center_y - radius, center_y + radius, step):
                for x in range(center_x - radius, center_x + radius, step):
                    # 检查点是否在圆内
                    if (x - center_x)**2 + (y - center_y)**2 <= radius**2:
                        # 获取该点的光流值
                        u = flow[y, x, 0]  # x方向速度
                        v = flow[y, x, 1]  # y方向速度
                        
                        # 计算速度大小，用于颜色映射
                        magnitude = np.sqrt(u**2 + v**2)
                        
                        # 降低阈值，显示更多流场信息，包括低速流场
                        if magnitude > 0.02:  # 进一步降低阈值以显示更多低速流场
                            # 使用平方根缩放，更好地显示低速流场
                            norm_mag = min(1.0, np.sqrt(magnitude) / np.sqrt(0.5))
                            
                            # 调整颜色映射，使低速流场更明显
                            # 蓝色(低速) -> 青色(中低速) -> 绿色(中速) -> 黄色(中高速) -> 红色(高速)
                            if norm_mag < 0.25:
                                # 蓝色到青色
                                color = (0, int(norm_mag * 4 * 255), 255)
                            elif norm_mag < 0.5:
                                # 青色到绿色
                                color = (0, 255, int((1 - (norm_mag - 0.25) * 4) * 255))
                            elif norm_mag < 0.75:
                                # 绿色到黄色
                                color = (int((norm_mag - 0.5) * 4 * 255), 255, 0)
                            else:
                                # 黄色到红色
                                color = (255, int((1 - (norm_mag - 0.75) * 4) * 255), 0)
                            
                            # 绘制箭头，根据速度级别使用不同的长度倍数
                            if norm_mag < 0.25:
                                # 蓝色到青色箭头，长度增大3倍
                                arrow_length = 15 + min(45, magnitude * 60)
                            elif norm_mag < 0.5:
                                # 青色到绿色箭头，长度增大5倍
                                arrow_length = 25 + min(75, magnitude * 100)
                            elif norm_mag < 0.75:
                                # 绿色到黄色箭头
                                arrow_length = 5 + min(15, magnitude * 20)
                            else:
                                # 黄色到红色箭头
                                arrow_length = 5 + min(15, magnitude * 20)
                            end_x = int(x + u * arrow_length)
                            end_y = int(y + v * arrow_length)
                            cv2.arrowedLine(flow_vis, (x, y), (end_x, end_y), color, 2, tipLength=0.3)
            
            # 绘制圆形区域边界
            cv2.circle(flow_vis, (center_x, center_y), radius, (255, 255, 255), 1)
            
            # 7. 调试窗口
            # 创建一个包含所有信息的图像
            debug_frame = flow_vis.copy()
            
            # 添加文本信息
            cv2.putText(debug_frame, f"Brightness: {norm_brightness:.2f}", (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(debug_frame, f"Motion: {norm_motion:.2f}", (10, 60), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(debug_frame, f"Vorticity: {norm_vorticity:.2f}", (10, 90), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(debug_frame, f"Divergence: {norm_divergence:.2f}", (10, 120), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(debug_frame, f"Turbulence: {norm_turbulence:.2f}", (10, 150), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(debug_frame, f"Frame: {video_player.frame_count}/{video_player.total_frames}", (10, 180), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # 显示原始视频
            cv2.imshow('Original Video', frame)
            
            # 显示流场可视化
            cv2.imshow("Flow Field Visualization", flow_vis)
            
            # 显示调试信息
            cv2.imshow('Schlieren Sonification (Press q to quit)', debug_frame)

            # 检查按键
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("用户请求退出")
                break
                
    except Exception as e:
        print(f"处理过程中发生错误: {e}")
    finally:
        # --- C. 清理 ---
        print("正在清理资源...")
        player.cleanup()
        video_player.release()
        cv2.destroyAllWindows()
        print("清理完成")

# --- 5. 运行 ---
if __name__ == "__main__":
    try:
        # 视频文件路径
        video_file = "wind004.mp4"
        
        # 使用修复后的schlierensound_rock.csd文件
        csd_file = "schlierensound_rock.csd"
        
        # 使用默认音频设备
        sonify_schlieren_video(video_file, csd_file)
    except Exception as e:
        print(f"发生错误: {e}")
    finally:
        cv2.destroyAllWindows()