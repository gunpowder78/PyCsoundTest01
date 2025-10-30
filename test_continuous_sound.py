import numpy as np
import ctcsound
import time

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
        """向 Csound 发送控制数据 (VDBB 核心)"""
        if self.is_playing:
            self.cs.setControlChannel(channel_name, float(value))
            
    def render_audio(self):
        """渲染一个 ksmps 大小的音频块 (VDBB 核心)"""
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

def test_continuous_sound():
    """测试连续声音，模拟数据变化"""
    print("正在加载 Csound...")
    player = CsoundPlayer("schlierensound_rock_fixed_continuous.csd")
    if not player.is_playing:
        return
    
    print("\n--- 开始测试连续声音 (按 Ctrl+C 退出) ---")
    
    try:
        start_time = time.time()
        frame_count = 0
        
        while player.is_playing:
            # 1. 渲染 Csound 音频 (关键!)
            if not player.render_audio():
                break
            
            # 2. 模拟数据变化
            current_time = time.time() - start_time
            
            # 创建缓慢变化的数据，模拟流场数据
            brightness = 0.5 + 0.3 * np.sin(current_time * 0.1)
            motion = 0.5 + 0.3 * np.sin(current_time * 0.15 + 0.5)
            
            # 3. 发送数据到 Csound
            player.set_channel("k_brightness", brightness)
            player.set_channel("k_motion", motion)
            
            # 4. 打印状态信息
            frame_count += 1
            if frame_count % 100 == 0:  # 每100帧打印一次
                print(f"时间: {current_time:.1f}s, 亮度: {brightness:.2f}, 运动: {motion:.2f}")
            
            # 5. 短暂休眠，避免CPU占用过高
            time.sleep(0.001)
            
    except KeyboardInterrupt:
        print("\n用户中断测试")
    finally:
        print("正在清理资源...")
        player.cleanup()

if __name__ == "__main__":
    try:
        test_continuous_sound()
    except Exception as e:
        print(f"发生错误: {e}")