#!/usr/bin/env python3
"""
Qt GUI for RealSense D405 - 30fps Version
Optimized for high frame rate recording.
"""

import sys
import os
import time

# Add current directory to path
sys.path.insert(0, os.getcwd())

# Import the main GUI class
from .gui_base import RealSenseGUI
from .core import RealSense3DRecorder
from PySide6.QtWidgets import QApplication

class RealSense30fpsGUI(RealSenseGUI):
    """30fps optimized version of RealSense GUI."""
    
    def __init__(self):
        # Initialize GUI first without recorder
        super().__init__()
        
        # Override recorder with 30fps config
        self.recorder = RealSense3DRecorder()  # Uses default 30fps config
        self.setWindowTitle("RealSense D405 - 30fps RGBD Recorder")
        print("📹 30fps RGBD mode enabled")
        print(f"🎯 Camera configured for {self.recorder.config.get('fps', 30)} fps")
        
        # Add FPS monitoring
        self.frame_count = 0
        self.fps_start_time = None
        self.fps_update_timer = None
        self.setup_fps_monitoring()
    
    def setup_fps_monitoring(self):
        """Setup FPS monitoring display."""
        from PySide6.QtCore import QTimer
        
        # Create FPS monitoring timer
        self.fps_update_timer = QTimer()
        self.fps_update_timer.timeout.connect(self.update_fps_display)
        self.fps_update_timer.start(2000)  # Update every 2 seconds
        
    def update_fps_display(self):
        """Update FPS display in window title."""
        if hasattr(self, 'camera_worker') and self.camera_worker and self.camera_worker.isRunning():
            # Calculate FPS from camera worker frames
            if hasattr(self.recorder, 'frame_count') and self.recorder.frame_count > 0:
                current_time = time.time()
                if not hasattr(self, 'fps_start_time') or self.fps_start_time is None:
                    self.fps_start_time = current_time
                    self.fps_last_count = 0
                
                elapsed = current_time - self.fps_start_time
                if elapsed > 0:
                    total_fps = self.recorder.frame_count / elapsed
                    
                    # Calculate recent FPS (last 2 seconds)
                    recent_frames = self.recorder.frame_count - getattr(self, 'fps_last_count', 0)
                    recent_fps = recent_frames / 2.0  # 2 second interval
                    
                    self.setWindowTitle(f"RealSense D405 - 30fps RGBD Recorder | Live: {recent_fps:.1f} fps | Avg: {total_fps:.1f} fps")
                    self.fps_last_count = self.recorder.frame_count

def main():
    """Main application entry point."""
    app = QApplication(sys.argv)
    app.setApplicationName("RealSense D405 30fps Recorder")
    
    print("🎬 Initializing 30fps RGBD Recorder...")
    
    # Check CUDA availability
    try:
        import cupy as cp
        if cp.cuda.is_available():
            device_count = cp.cuda.runtime.getDeviceCount()
            meminfo = cp.cuda.runtime.memGetInfo()
            print(f"✅ CUDA: {device_count} device(s), {meminfo[1]/1024**3:.1f}GB total")
        else:
            print("⚠️ CUDA devices detected but not available")
    except ImportError:
        print("⚠️ CUDA not available - using CPU optimization")
    except Exception as e:
        print(f"⚠️ CUDA check failed: {e}")
    
    # Create and show 30fps GUI
    window = RealSense30fpsGUI()
    window.show()
    
    print("🎬 30fps Recorder Ready!")
    print("💡 30fps Features:")
    print("   • High frame rate color + depth recording")
    print("   • CUDA acceleration for array operations")
    print("   • Optimized preview (point clouds disabled during preview)")
    print("   • Real-time RGBD alignment")
    print("   • Emergency stop: Ctrl+Alt+S")
    print("\n📷 Connect your D405 camera and click 'Connect Camera'")
    
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())