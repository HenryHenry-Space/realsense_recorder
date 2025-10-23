#!/usr/bin/env python3
"""
Test 30fps recording functionality
"""

from realsense_recorder.core import RealSense3DRecorder
import time
import os
import pyrealsense2 as rs
import numpy as np

def test_30fps():
    """Test 30fps recording."""
    print("=== 30fps RGBD Test ===")
    
    # Test with default 30fps config
    recorder = RealSense3DRecorder()
    
    if not recorder.initialize_camera():
        print("❌ Failed to initialize camera!")
        return False
    
    print("✅ Camera ready for 30fps!")
    print("\nStarting 10-second 30fps test recording...")
    print("📊 Target: 300 frames at 30fps")
    
    # Start recording
    recorder.start_recording()
    
    # Record frames for 10 seconds
    start_time = time.time()
    frame_count = 0
    last_fps_check = start_time
    
    try:
        while time.time() - start_time < 10.0:
            # Capture frames during recording
            try:
                frames = recorder.pipeline.wait_for_frames(timeout_ms=50)  # Shorter timeout for 30fps
                if frames:
                    # Fast frame processing - skip point clouds for speed test
                    color_frame = frames.get_color_frame()
                    depth_frame = frames.get_depth_frame()
                    
                    color_image = None
                    depth_image = None
                    
                    if color_frame:
                        color_image = np.asanyarray(color_frame.get_data())
                    if depth_frame:
                        depth_image = np.asanyarray(depth_frame.get_data())
                    
                    # Add frames to recording queue (no point clouds for speed)
                    if recorder.is_recording and (color_image is not None or depth_image is not None):
                        timestamp = time.time()
                        frame_data = (color_image, depth_image, None, timestamp, frame_count)  # None for points
                        try:
                            recorder.frame_queue.put_nowait(frame_data)
                            frame_count += 1
                            
                            # Print FPS every 2 seconds
                            current_time = time.time()
                            if current_time - last_fps_check >= 2.0:
                                elapsed = current_time - start_time
                                current_fps = frame_count / elapsed
                                remaining = 10 - int(elapsed)
                                print(f"Recording... {remaining}s remaining | {frame_count} frames | {current_fps:.1f} fps")
                                last_fps_check = current_time
                                
                        except:
                            print("⚠️ Frame queue full, dropping frame")
                            
            except Exception as e:
                # Timeout or other error, continue
                pass
                        
    except Exception as e:
        print(f"Recording error: {e}")
    
    total_time = time.time() - start_time
    achieved_fps = frame_count / total_time
    
    print(f"\nStopping recording...")
    print(f"📊 Performance: {frame_count} frames in {total_time:.2f}s = {achieved_fps:.1f} fps")
    
    # Stop recording
    recorder.stop_recording()
    
    # Check results
    if recorder.output_dir and os.path.exists(recorder.output_dir):
        files = os.listdir(recorder.output_dir)
        video_files = [f for f in files if f.endswith('.mp4')]
        
        print(f"\n✅ Recording saved to: {recorder.output_dir}")
        print(f"📁 Total files created: {len(files)}")
        print(f"🎬 Video files: {len(video_files)}")
        
        # Check file sizes
        for video in video_files:
            file_path = os.path.join(recorder.output_dir, video)
            file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
            print(f"  - {video}: {file_size:.2f} MB")
            
        # Performance assessment
        if achieved_fps >= 25:
            print(f"\n🎉 Excellent! Achieved {achieved_fps:.1f} fps (target: 30 fps)")
        elif achieved_fps >= 20:
            print(f"\n👍 Good! Achieved {achieved_fps:.1f} fps (target: 30 fps)")
            print("💡 Consider enabling CUDA acceleration for better performance")
        else:
            print(f"\n⚠️ Low performance: {achieved_fps:.1f} fps (target: 30 fps)")
            print("💡 Recommendations:")
            print("  - Enable CUDA acceleration")
            print("  - Use USB 3.0+ connection")
            print("  - Close other applications")
            print("  - Check system resources")
            
        return True
    else:
        print("❌ No output files found!")
        return False

def main():
    print("RealSense D405 - 30fps Performance Test")
    print("======================================")
    
    try:
        # Check CUDA availability
        try:
            import cupy as cp
            if cp.cuda.is_available():
                meminfo = cp.cuda.runtime.memGetInfo()
                print(f"🚀 CUDA Available: {meminfo[1]/1024**3:.1f}GB total GPU memory")
            else:
                print("⚠️ CUDA not available - performance may be limited")
        except ImportError:
            print("❌ CuPy not installed - install with: pip install cupy-cuda12x")
            print("⚠️ Proceeding with CPU-only mode")
        
        print()
        success = test_30fps()
        
        if success:
            print("\n📖 Next steps for 30fps recording:")
            print("  1. Launch 30fps GUI: ./start.sh --30fps")
            print("  2. Use fast storage (SSD) for large recordings")
            print("  3. Monitor performance with nvidia-smi during recording")
            
        else:
            print("\n❌ 30fps test failed. Try standard mode: ./start.sh --test")
            
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()