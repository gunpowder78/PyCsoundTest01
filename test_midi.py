import time
import subprocess
import numpy as np
import threading
import mido

class CsoundPlayer:
    def __init__(self, csd_file):
        self.csd_file = csd_file
        self.process = None
        self.running = False
        self.midi_port = None
        
    def start(self):
        """启动Csound引擎"""
        try:
            # 设置MIDI端口
            self.midi_port = mido.open_output('Csound')
            
            # 使用subprocess启动Csound
            self.process = subprocess.Popen(
                ["csound", "-odac", "-+rtmidi=virtualmidi", self.csd_file],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # 等待一小段时间确保Csound启动
            time.sleep(2)
            
            # 检查进程是否还在运行
            if self.process.poll() is None:
                self.running = True
                print("Csound引擎已启动")
                return True
            else:
                # 获取错误信息
                stdout, stderr = self.process.communicate()
                print(f"CSD文件编译失败:")
                print(f"stdout: {stdout}")
                print(f"stderr: {stderr}")
                return False
                
        except Exception as e:
            print(f"启动Csound引擎时出错: {e}")
            return False
    
    def stop(self):
        """停止Csound引擎"""
        if self.process is not None and self.running:
            self.process.terminate()
            self.process.wait()
            self.running = False
            print("Csound引擎已停止")
        
        if self.midi_port is not None:
            self.midi_port.close()
    
    def update_data(self, brightness, motion):
        """通过MIDI更新数据"""
        try:
            # 通过MIDI发送数据
            # 控制器1用于亮度，控制器2用于运动
            # 将0-1范围映射到0-127的MIDI值
            brightness_midi = int(brightness * 127)
            motion_midi = int(motion * 127)
            
            # 发送MIDI控制信号
            self.midi_port.send(mido.Message('control_change', channel=0, control=1, value=brightness_midi))
            self.midi_port.send(mido.Message('control_change', channel=0, control=2, value=motion_midi))
            return True
        except Exception as e:
            print(f"更新数据时出错: {e}")
            return False

def main():
    print("开始MIDI通信测试...")
    
    # 初始化Csound播放器
    csound_player = CsoundPlayer("test_midi.csd")
    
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