#!/usr/bin/env python3
"""
Entry point for RealSense 30fps GUI application.
"""

def main():
    """Main entry point for 30fps GUI."""
    import sys
    from PySide6.QtWidgets import QApplication
    from realsense_recorder.gui_30fps import RealSense30fpsGUI
    
    app = QApplication(sys.argv)
    app.setApplicationName("RealSense D405 30fps Recorder")
    
    print("🎬 Initializing RealSense D405 30fps RGBD Recorder...")
    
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
    print("💡 Features:")
    print("   • True 30fps RGBD recording")
    print("   • CUDA acceleration")
    print("   • Real-time preview")
    print("   • Emergency stop: Ctrl+Alt+S")
    print("\n📷 Connect your D405 camera and click 'Connect Camera'")
    
    return app.exec()

if __name__ == "__main__":
    import sys
    sys.exit(main())