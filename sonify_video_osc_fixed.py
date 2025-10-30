import cv2
import numpy as np
import time
import threading
from queue import Queue
import subprocess
import os
import platform
import sys
import socket
import struct

# 视频文件路径
VIDEO_FILE_PATH = "wind004.mp4"

class CsoundPlayer:
    """Csound音频引擎封装 - OSC版本"""
    def __init__(self, csd_file, device_id=None):
        self.csound_process = None
        self.csd_file = csd_file
        self.device_id = device_id
        self.is_running = False
        self.osc_socket = None
        
    def start(self):
        """启动Csound引擎"""
        cmd = ["csound", "-odac"]
        
        # 添加设备ID（如果指定）
        if self.device_id is not None:
            cmd.extend(["-iadc", "-odac", f"-+rtaudio=portaudio", f"-+rtmidi=null", f"--output-device={self.device_id}"])
        
        cmd.append(self.csd_file)
        
        try:
            # 使用更可靠的方式启动Csound
            if platform.system() == "Windows":
                # Windows系统
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                self.csound_process = subprocess.Popen(
                    cmd,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    startupinfo=startupinfo
                )
            else:
                # Linux/Mac系统
                self.csound_process = subprocess.Popen(
                    cmd,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
            
            self.is_running = True
            print(f"Csound引擎已启动，使用设备ID: {self.device_id}")
            
            # 等待Csound初始化
            time.sleep(2)
            
            # 初始化OSC通信
            try:
                self.osc_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                print("OSC通信已初始化")
            except Exception as e:
                print(f"OSC初始化失败: {e}")
            
            return True
        except Exception as e:
            print(f"启动Csound失败: {e}")
            return False
    
    def send_data(self, brightness, motion):
        """发送数据到Csound - OSC版本"""
        if not self.is_running or not self.osc_socket:
            return False
            
        try:
            # 发送亮度值
            self._send_osc_message("/brightness", brightness)
            
            # 发送运动值
            self._send_osc_message("/motion", motion)
            
            return True
        except Exception as e:
            print(f"发送OSC数据失败: {e}")
            return False
    
    def _send_osc_message(self, address, value):
        """发送OSC消息"""
        # 构建OSC消息
        # OSC消息格式: 地址字符串 + 类型标签 + 参数值
        addr = address.encode('utf-8')
        type_tag = ",f".encode('utf-8')
        
        # 填充地址到4字节边界
        addr_padded = self._pad_to_4(addr)
        
        # 填充类型标签到4字节边界
        type_tag_padded = self._pad_to_4(type_tag)
        
        # 将浮点数转换为4字节
        value_bytes = struct.pack('>f', float(value))
        
        # 组合消息
        message = addr_padded + type_tag_padded + value_bytes
        
        # 发送到Csound的默认OSC端口（通常为50002）
        self.osc_socket.sendto(message, ('localhost', 50002))
    
    def _pad_to_4(self, data):
        """填充数据到4字节边界"""
        # 添加空字节直到长度是4的倍数
        while len(data) % 4 != 0:
            data += b'\x00'
        return data
    
    def stop(self):
        """停止Csound引擎"""
        self.is_running = False
        if self.osc_socket:
            try:
                self.osc_socket.close()
            except:
                pass
                
        if self.csound_process:
            try:
                self.csound_process.terminate()
                self.csound_process.wait(timeout=5)
                print("Csound引擎已停止")
            except Exception as e:
                print(f"停止Csound失败: {e}")

class VideoPlayer:
    """视频播放器封装"""
    def __init__(self, video_path):
        self.video_path = video_path
        self.cap = None
        self.frame_count = 0
        self.fps = 0
        self.width = 0
        self.height = 0
        
    def start(self):
        """初始化视频"""
        self.cap = cv2.VideoCapture(self.video_path)
        if not self.cap.isOpened():
            print(f"无法打开视频文件: {self.video_path}")
            return False
            
        self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        print(f"视频加载成功: {self.width}x{self.height}, {self.fps}FPS, {self.frame_count}帧")
        return True
    
    def read_frame(self):
        """读取下一帧"""
        if self.cap:
            ret, frame = self.cap.read()
            if ret:
                return frame
        return None
    
    def release(self):
        """释放视频资源"""
        if self.cap:
            self.cap.release()

def calculate_optical_flow(prev_gray, curr_gray):
    """计算光流"""
    if prev_gray is None or curr_gray is None:
        return None
        
    # 使用Farneback算法计算稠密光流
    flow = cv2.calcOpticalFlowFarneback(
        prev_gray, curr_gray, None, 
        0.5, 3, 15, 3, 5, 1.2, 0
    )
    return flow

def extract_flow_features(flow):
    """从光流中提取特征"""
    if flow is None:
        return 0, 0, 0, 0, 0
    
    # 计算速度大小和方向
    magnitude, angle = cv2.cartToPolar(flow[..., 0], flow[..., 1])
    
    # 平均运动速度
    avg_motion = np.mean(magnitude)
    
    # 涡度 (vorticity) - 流体旋转的度量
    # 计算速度场的旋度
    dy, dx = np.gradient(flow[..., 0])
    dy2, dx2 = np.gradient(flow[..., 1])
    vorticity = dx2 - dy
    avg_vorticity = np.mean(np.abs(vorticity))
    
    # 散度 (divergence) - 流体膨胀或收缩的度量
    divergence = dx + dy2
    avg_divergence = np.mean(np.abs(divergence))
    
    # 湍流强度 (turbulence) - 速度变化的度量
    turbulence = np.std(magnitude)
    
    return avg_motion, avg_vorticity, avg_divergence, turbulence, np.mean(angle)

def normalize_data(value, min_val=0, max_val=1):
    """归一化数据到0-1范围"""
    return (max(min(value, max_val), min_val) - min_val) / (max_val - min_val)

def sonify_schlieren_video(video_path, csd_file="schlierensound_rock_robust_osc_fixed.csd", device_id=17):
    """声化纹影视频 - OSC版本"""
    print("开始纹影视频声化实验...")
    
    # 初始化Csound和视频
    csound_player = CsoundPlayer(csd_file, device_id)
    video_player = VideoPlayer(video_path)
    
    if not csound_player.start():
        print("无法启动Csound，退出")
        return
    
    if not video_player.start():
        print("无法加载视频，退出")
        csound_player.stop()
        return
    
    # 创建显示窗口
    cv2.namedWindow("Schlieren Video Sonification", cv2.WINDOW_NORMAL)
    
    # 读取第一帧
    prev_frame = video_player.read_frame()
    if prev_frame is None:
        print("无法读取视频帧")
        csound_player.stop()
        video_player.release()
        return
    
    # 转换为灰度图
    prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
    
    # 创建圆形掩模（假设纹影视频是圆形的）
    center = (video_player.width // 2, video_player.height // 2)
    radius = min(video_player.width, video_player.height) // 2 - 10
    mask = np.zeros((video_player.height, video_player.width), dtype=np.uint8)
    cv2.circle(mask, center, radius, 255, -1)
    
    # 帧计数器
    frame_count = 0
    
    # 时间平滑缓冲区
    smooth_window = 5
    brightness_history = [0.5] * smooth_window  # 初始化为中间值
    motion_history = [0.5] * smooth_window      # 初始化为中间值
    
    try:
        while True:
            # 读取下一帧
            curr_frame = video_player.read_frame()
            if curr_frame is None:
                print("视频播放完毕")
                break
            
            # 转换为灰度图
            curr_gray = cv2.cvtColor(curr_frame, cv2.COLOR_BGR2GRAY)
            
            # 应用圆形掩模
            masked_prev = cv2.bitwise_and(prev_gray, prev_gray, mask=mask)
            masked_curr = cv2.bitwise_and(curr_gray, curr_gray, mask=mask)
            
            # 计算光流
            flow = calculate_optical_flow(masked_prev, masked_curr)
            
            # 提取流体特征
            avg_motion, avg_vorticity, avg_divergence, turbulence, avg_angle = extract_flow_features(flow)
            
            # 计算亮度（使用掩模区域内的平均亮度）
            brightness = np.mean(masked_curr) / 255.0
            
            # 归一化数据
            brightness = normalize_data(brightness)
            motion = normalize_data(avg_motion * 10)  # 放大运动信号
            
            # 确保最小值，避免完全静音
            brightness = max(brightness, 0.05)
            motion = max(motion, 0.05)
            
            # 时间平滑
            brightness_history.pop(0)
            brightness_history.append(brightness)
            motion_history.pop(0)
            motion_history.append(motion)
            
            smooth_brightness = np.mean(brightness_history)
            smooth_motion = np.mean(motion_history)
            
            # 使用OSC发送数据
            csound_player.send_data(smooth_brightness, smooth_motion)
            
            # 可视化光流（可选）
            if flow is not None:
                # 创建彩色可视化
                hsv = np.zeros((video_player.height, video_player.width, 3), dtype=np.uint8)
                hsv[..., 1] = 255
                
                mag, ang = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                hsv[..., 0] = ang * 180 / np.pi / 2
                hsv[..., 2] = cv2.normalize(mag, None, 0, 255, cv2.NORM_MINMAX)
                
                flow_rgb = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
                
                # 显示原始视频和光流
                display = np.hstack((curr_frame, flow_rgb))
            else:
                display = curr_frame
            
            # 添加文本信息
            cv2.putText(display, f"Frame: {frame_count}/{video_player.frame_count}", 
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(display, f"Brightness: {smooth_brightness:.3f}", 
                        (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(display, f"Motion: {smooth_motion:.3f}", 
                        (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # 显示图像
            cv2.imshow("Schlieren Video Sonification", display)
            
            # 更新前一帧
            prev_gray = curr_gray.copy()
            frame_count += 1
            
            # 检查按键
            key = cv2.waitKey(1) & 0xFF
            if key == 27 or key == ord('q'):  # ESC或q键退出
                print("用户终止播放")
                break
                
    except KeyboardInterrupt:
        print("用户中断")
    except Exception as e:
        print(f"处理过程中出错: {e}")
    finally:
        # 清理资源
        cv2.destroyAllWindows()
        video_player.release()
        csound_player.stop()
        print("声化实验结束")

if __name__ == "__main__":
    # 使用OSC版本的CSD文件
    sonify_schlieren_video(VIDEO_FILE_PATH, "schlierensound_rock_robust_osc_fixed.csd", device_id=17)