#!/usr/bin/env python3
"""
Test optimized 30fps recording performance
Validates the enhanced pipeline optimizations.
"""

from realsense_recorder.core import RealSense3DRecorder
import time
import os
import pyrealsense2 as rs
import numpy as np
import threading

def test_optimized_30fps():
    """Test optimized 30fps recording with performance monitoring."""
    print("🎯 === OPTIMIZED 30fps RGBD Test ===")
    print("Testing enhanced pipeline with:")
    print("  • Smart frame dropping")
    print("  • Optimized video codecs") 
    print("  • Reduced memory copies")
    print("  • Non-blocking queue operations")
    print()
    
    # Test with optimized 30fps config (uses default)
    recorder = RealSense3DRecorder()
    
    if not recorder.initialize_camera():
        print("❌ Failed to initialize camera!")
        return False
    
    print("✅ Camera ready for optimized 30fps!")
    print("\nStarting 15-second optimized test recording...")
    print("📊 Target: 450 frames at 30fps (15 seconds)")
    
    # Performance monitoring
    frame_times = []
    queue_full_count = 0
    
    # Start recording
    recorder.start_recording()
    
    # Record frames for 15 seconds with monitoring
    start_time = time.time()
    frame_count = 0
    last_fps_check = start_time
    last_status_time = start_time
    
    try:
        while time.time() - start_time < 15.0:
            # Capture frames during recording
            try:
                frame_start = time.time()
                frames = recorder.pipeline.wait_for_frames(timeout_ms=50)  # Shorter timeout
                
                if frames:
                    color_image, depth_image, points = recorder.process_frames(frames, preview_mode=True)  # Use preview mode for speed
                    
                    # Add frames to recording queue with monitoring
                    if recorder.is_recording:
                        timestamp = time.time()
                        frame_data = (color_image, depth_image, points, timestamp, frame_count)
                        
                        try:
                            # Non-blocking queue add
                            recorder.frame_queue.put_nowait(frame_data)
                            frame_count += 1
                            
                            # Track frame timing
                            frame_time = time.time() - frame_start
                            frame_times.append(frame_time)
                            
                        except:
                            # Queue full - expected at high fps
                            queue_full_count += 1
                            
                        # Performance monitoring every 2 seconds
                        current_time = time.time()
                        if current_time - last_status_time >= 2.0:
                            elapsed = current_time - start_time
                            current_fps = frame_count / elapsed
                            remaining = 15 - int(elapsed)
                            avg_frame_time = np.mean(frame_times[-60:]) * 1000 if frame_times else 0  # Last 2 seconds
                            
                            print(f"⏱️  {remaining:2d}s remaining | {frame_count:3d} frames | {current_fps:5.1f} fps | {avg_frame_time:4.1f}ms/frame | Queue drops: {queue_full_count}")
                            last_status_time = current_time
                            
            except Exception as e:
                # Timeout or other error - continue recording
                pass
                        
    except Exception as e:
        print(f"Recording error: {e}")
    
    total_time = time.time() - start_time
    achieved_fps = frame_count / total_time
    
    print(f"\n🏁 Stopping optimized recording...")
    print(f"📊 Raw Performance: {frame_count} frames in {total_time:.2f}s = {achieved_fps:.1f} fps")
    print(f"📈 Efficiency: {(achieved_fps/30)*100:.1f}% of target 30fps")
    print(f"⚠️  Queue overruns: {queue_full_count} (expected at high fps)")
    
    # Stop recording
    recorder.stop_recording()
    
    # Performance analysis
    if frame_times:
        avg_frame_time = np.mean(frame_times) * 1000
        max_frame_time = np.max(frame_times) * 1000  
        min_frame_time = np.min(frame_times) * 1000
        p95_frame_time = np.percentile(frame_times, 95) * 1000
        
        print(f"\n📈 Frame Processing Analysis:")
        print(f"   Average: {avg_frame_time:.1f}ms per frame")
        print(f"   95th percentile: {p95_frame_time:.1f}ms")
        print(f"   Range: {min_frame_time:.1f}ms - {max_frame_time:.1f}ms")
        print(f"   Target for 30fps: 33.3ms per frame")
        
    # Check results 
    if recorder.output_dir and os.path.exists(recorder.output_dir):
        print(f"\n✅ Recording saved to: {recorder.output_dir}")
        
        # Check file sizes
        try:
            files = os.listdir(recorder.output_dir)
            for file in files:
                if file.endswith(('.mp4', '.npz')):
                    size = os.path.getsize(os.path.join(recorder.output_dir, file))
                    print(f"   📁 {file}: {size / (1024*1024):.1f}MB")
        except:
            pass
        
        # Performance verdict
        if achieved_fps >= 25:
            print(f"\n🎉 EXCELLENT: {achieved_fps:.1f} fps - Near real-time performance!")
        elif achieved_fps >= 20:
            print(f"\n🚀 GREAT: {achieved_fps:.1f} fps - High-quality performance!")  
        elif achieved_fps >= 15:
            print(f"\n✅ GOOD: {achieved_fps:.1f} fps - Solid recording performance!")
        elif achieved_fps >= 10:
            print(f"\n⚠️  MODERATE: {achieved_fps:.1f} fps - Acceptable for many uses")
        else:
            print(f"\n🔧 NEEDS WORK: {achieved_fps:.1f} fps - Consider further optimization")
            
        return achieved_fps >= 15  # Success threshold
    else:
        print("❌ Recording failed - no output files found")
        return False

def main():
    """Main function."""
    success = test_optimized_30fps()
    
    print("\n" + "="*60)
    if success:
        print("🎯 30fps optimization test completed successfully!")
        print("💡 Tips:")
        print("   • Use ./start.sh to launch optimized recorder")
        print("   • Monitor CPU/GPU usage during recording") 
        print("   • Consider SSD storage for best I/O performance")
    else:
        print("⚠️  30fps optimization needs further work")
        print("💡 Try:")
        print("   • ./start.sh --test for basic camera test")
        print("   • Check camera connection and settings")
        
if __name__ == "__main__":
    main()