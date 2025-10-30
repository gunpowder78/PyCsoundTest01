import time
import numpy as np
import ctypes
import threading

class CsoundPlayer:
    def __init__(self, csd_file):
        self.csd_file = csd_file
        self.csound_process = None
        self.running = False
        
    def start(self):
        """启动Csound引擎"""
        try:
            # 使用subprocess启动Csound
            import subprocess
            self.csound_process = subprocess.Popen(
                ["csound", "-odac", self.csd_file],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.running = True
            print("Csound引擎已启动")
            
            return True
                
        except Exception as e:
            print(f"启动Csound引擎时出错: {e}")
            return False
    
    def stop(self):
        """停止Csound引擎"""
        if self.csound_process is not None and self.running:
            self.running = False
            self.csound_process.terminate()
            print("Csound引擎已停止")
    
    def update_data(self, brightness, motion):
        """通过文件更新数据"""
        try:
            # 将数据写入文件
            with open("sonify_data.txt", "w") as f:
                f.write(f"{brightness}\n")
            return True
        except Exception as e:
            print(f"更新数据时出错: {e}")
            return False

def main():
    print("开始文件通信测试...")
    
    # 初始化Csound播放器
    csound_player = CsoundPlayer("schlierensound_rock_robust_final.csd")
    
    # 启动Csound
    if not csound_player.start():
        print("无法启动Csound，退出程序")
        return
    
    # 模拟数据变化
    try:
        for i in range(100):
            # 生成模拟数据
            brightness = 0.2 + 0.2 * np.sin(i * 0.1)  # 0.0-0.4之间的正弦波
            motion = np.random.random()  # 0.0-1.0之间的随机值
            
            # 更新数据
            csound_player.update_data(brightness, motion)
            
            # 打印调试信息
            print(f"亮度: {brightness:.3f}, 运动: {motion:.3f}")
            
            # 等待一段时间
            time.sleep(0.5)
    
    except KeyboardInterrupt:
        print("\n用户中断，正在退出...")
    
    finally:
        # 清理资源
        csound_player.stop()

if __name__ == "__main__":
    main()