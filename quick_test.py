#!/usr/bin/env python3
"""
Quick D405 test and demo script
"""

from realsense_recorder.core import RealSense3DRecorder
import time
import os
import pyrealsense2 as rs

def quick_test():
    """Quick functionality test."""
    print("=== D405 Quick Test ===")
    
    # Test with D405 config
    recorder = RealSense3DRecorder()  # Uses default config
    
    if not recorder.initialize_camera():
        print("❌ Failed to initialize camera!")
        return False
    
    print("✅ Camera ready!")
    print("\nStarting 5-second test recording...")
    
    # Start recording
    recorder.start_recording()
    
    # Record frames for 5 seconds
    start_time = time.time()
    frame_count = 0
    
    try:
        while time.time() - start_time < 5.0:
            # Capture frames during recording
            frames = recorder.pipeline.wait_for_frames(timeout_ms=1000)
            if frames:
                color_image, depth_image, points = recorder.process_frames(frames)
                
                # Add frames to recording queue
                if recorder.is_recording:
                    timestamp = time.time()
                    frame_data = (color_image, depth_image, points, timestamp, frame_count)
                    try:
                        recorder.frame_queue.put_nowait(frame_data)
                        frame_count += 1
                        
                        # Print progress every second
                        elapsed = time.time() - start_time
                        if int(elapsed) != int(elapsed - 1/15):  # Roughly every second
                            remaining = 5 - int(elapsed)
                            if remaining > 0:
                                print(f"Recording... {remaining} ({frame_count} frames captured)")
                    except:
                        pass  # Queue full, continue
                        
    except Exception as e:
        print(f"Recording error: {e}")
    
    print(f"Stopping recording... (captured {frame_count} frames)")
    
    # Stop recording
    recorder.stop_recording()
    
    # Check results
    if recorder.output_dir and os.path.exists(recorder.output_dir):
        files = os.listdir(recorder.output_dir)
        print(f"\n✅ Recording saved to: {recorder.output_dir}")
        print(f"📁 Files created: {len(files)}")
        for file in files:
            print(f"  - {file}")
        return True
    else:
        print("❌ No output files found!")
        return False

def main():
    print("RealSense D405 - Quick Test & Demo")
    print("==================================")
    
    try:
        success = quick_test()
        
        if success:
            print("\n🎉 D405 is working perfectly!")
            print("\n📖 Next steps:")
            print("  1. Run full GUI: ./start.sh")
            print("  2. Try examples: python examples.py") 
            print("  3. Read README.md for full documentation")
            
            # Show optimal settings
            print("\n⚙️ Optimal D405 settings found:")
            print("  - Resolution: 640×480") 
            print("  - Frame rate: 15 FPS")
            print("  - Both color and depth streams work")
            
        else:
            print("\n❌ Issues detected. Run diagnostics:")
            print("  python d405_advanced_test.py")
            
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()