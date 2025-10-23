#!/usr/bin/env python3
"""
Command-Line Interface for RealSense D405 3D Video Recorder
Simple menu-based interface that avoids GUI issues.
"""

import os
import time
import sys
from datetime import datetime
import threading

from .core import RealSense3DRecorder

class CLIRecorder:
    """Command-line interface for RealSense D405 recording."""
    
    def __init__(self):
        """Initialize CLI recorder."""
        self.recorder = None
        self.connected = False
        self.recording_thread = None
        
        print("🎥 RealSense D405 3D Video Recorder - CLI")
        print("=" * 50)
        
    def init_recorder(self):
        """Initialize the recorder."""
        try:
            print("📦 Initializing recorder with 30fps config...")
            self.recorder = RealSense3DRecorder()  # Uses default 30fps config
            print("✅ Recorder initialized for 30fps RGBD recording")
            return True
        except Exception as e:
            print(f"⚠️ Warning: {e}")
            print("📦 Falling back to default config...")
            try:
                self.recorder = RealSense3DRecorder()
                print("✅ Recorder initialized with default config")
                return True
            except Exception as e2:
                print(f"❌ Failed to initialize recorder: {e2}")
                return False
    
    def connect_camera(self):
        """Connect to the camera."""
        if self.connected:
            print("📷 Camera is already connected")
            return True
            
        print("🔌 Connecting to RealSense D405...")
        try:
            if self.recorder.initialize_camera():
                self.connected = True
                print("✅ Camera connected successfully!")
                print("📊 Camera ready for recording")
                return True
            else:
                print("❌ Failed to connect to camera")
                return False
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def disconnect_camera(self):
        """Disconnect from camera."""
        if not self.connected:
            print("📷 Camera is not connected")
            return
            
        print("🔌 Disconnecting camera...")
        try:
            if self.recorder:
                self.recorder.cleanup()
            self.connected = False
            print("✅ Camera disconnected")
        except Exception as e:
            print(f"⚠️ Disconnect error: {e}")
    
    def start_recording(self, duration=None):
        """Start recording with optional duration."""
        if not self.connected:
            print("❌ Camera not connected. Connect first.")
            return False
            
        if self.recorder.is_recording:
            print("⚠️ Already recording!")
            return False
        
        try:
            print("🔴 Starting recording...")
            self.recorder.start_recording()
            
            if duration:
                print(f"⏰ Recording for {duration} seconds...")
                print("💡 Press Ctrl+C to stop early")
                
                def stop_after_duration():
                    time.sleep(duration)
                    if self.recorder.is_recording:
                        self.stop_recording()
                
                self.recording_thread = threading.Thread(target=stop_after_duration, daemon=True)
                self.recording_thread.start()
            else:
                print("🔴 Recording started - press Enter to stop...")
                
            return True
            
        except Exception as e:
            print(f"❌ Recording error: {e}")
            return False
    
    def stop_recording(self):
        """Stop recording."""
        if not self.recorder.is_recording:
            print("⚠️ Not currently recording")
            return False
            
        try:
            print("⏹️ Stopping recording...")
            self.recorder.stop_recording()
            
            output_dir = getattr(self.recorder, 'output_dir', 'Unknown')
            print(f"✅ Recording completed!")
            print(f"📁 Saved to: {output_dir}")
            
            if output_dir and output_dir != 'Unknown':
                self.show_recording_info(output_dir)
            
            return True
            
        except Exception as e:
            print(f"❌ Stop recording error: {e}")
            return False
    
    def show_recording_info(self, directory):
        """Show information about a recording."""
        try:
            if os.path.exists(directory):
                files = os.listdir(directory)
                print(f"\n📄 Recording contains {len(files)} files:")
                for file in files:
                    file_path = os.path.join(directory, file)
                    size_mb = os.path.getsize(file_path) / (1024 * 1024)
                    print(f"  • {file} ({size_mb:.1f} MB)")
            print()
        except Exception as e:
            print(f"⚠️ Could not show recording info: {e}")
    
    def list_recordings(self):
        """List all recordings in current directory."""
        try:
            recordings = [d for d in os.listdir('.') if d.startswith('recording_') and os.path.isdir(d)]
            
            if not recordings:
                print("📁 No recordings found in current directory")
                return
                
            recordings.sort(reverse=True)  # Most recent first
            print(f"\n📁 Found {len(recordings)} recordings:")
            
            for i, recording in enumerate(recordings[:10], 1):
                try:
                    # Get recording stats
                    rec_path = recording
                    raw_data_path = os.path.join(rec_path, 'raw_data.npz')
                    metadata_path = os.path.join(rec_path, 'metadata.json')
                    
                    size = sum(os.path.getsize(os.path.join(rec_path, f)) 
                              for f in os.listdir(rec_path) if os.path.isfile(os.path.join(rec_path, f)))
                    size_mb = size / (1024 * 1024)
                    
                    # Get timestamp from name
                    timestamp_str = recording.split('_', 1)[1] if '_' in recording else "unknown"
                    
                    status = "✅" if os.path.exists(raw_data_path) else "⚠️"
                    print(f"  {i:2d}. {status} {recording} ({size_mb:.1f} MB) - {timestamp_str}")
                    
                except Exception as e:
                    print(f"  {i:2d}. ⚠️ {recording} (error reading info)")
            
            if len(recordings) > 10:
                print(f"     ... and {len(recordings) - 10} more")
            print()
            
        except Exception as e:
            print(f"❌ Error listing recordings: {e}")
    
    def show_status(self):
        """Show current status."""
        print("\n" + "=" * 50)
        print("📊 CURRENT STATUS")
        print("=" * 50)
        
        # Recorder status
        if self.recorder:
            print("📦 Recorder: ✅ Initialized")
        else:
            print("📦 Recorder: ❌ Not initialized")
        
        # Connection status
        if self.connected:
            print("📷 Camera: ✅ Connected")
        else:
            print("📷 Camera: ❌ Disconnected")
        
        # Recording status
        if self.recorder and hasattr(self.recorder, 'is_recording'):
            if self.recorder.is_recording:
                duration = 0
                if hasattr(self.recorder, 'recording_start_time') and self.recorder.recording_start_time:
                    duration = time.time() - self.recorder.recording_start_time
                    
                minutes, seconds = divmod(int(duration), 60)
                print(f"🔴 Recording: ✅ Active ({minutes:02d}:{seconds:02d})")
                
                output_dir = getattr(self.recorder, 'output_dir', 'Unknown')
                if output_dir != 'Unknown':
                    print(f"📁 Output: {output_dir}")
            else:
                print("🔴 Recording: ⏸️ Stopped")
        else:
            print("🔴 Recording: ❓ Unknown")
        
        print("=" * 50)
    
    def show_menu(self):
        """Show main menu."""
        print("\n🎛️ MAIN MENU")
        print("-" * 30)
        print("1. 🔌 Connect Camera")
        print("2. 🔴 Start Recording") 
        print("3. ⏹️ Stop Recording")
        print("4. ⏰ Timed Recording")
        print("5. 📊 Show Status")
        print("6. 📁 List Recordings")
        print("7. 🔌 Disconnect Camera")
        print("8. ❓ Help")
        print("9. 🚪 Exit")
        print("-" * 30)
    
    def show_help(self):
        """Show help information."""
        print("\n❓ HELP")
        print("-" * 40)
        print("This is a command-line interface for the")
        print("RealSense D405 3D video recorder.")
        print("")
        print("📋 Basic Workflow:")
        print("  1. Connect Camera (option 1)")
        print("  2. Start Recording (option 2 or 4)")
        print("  3. Stop Recording (option 3)")
        print("  4. Check recordings (option 6)")
        print("")
        print("💡 Tips:")
        print("  • Use timed recording for automated capture")
        print("  • Check status regularly to monitor recording")
        print("  • Recordings are saved in timestamped folders")
        print("  • Each recording contains color video, depth video,")
        print("    point clouds, and raw data")
        print("")
        print("🔧 Optimal D405 Settings:")
        print("  • Resolution: 640×480")
        print("  • Frame rate: 15 FPS") 
        print("  • Range: 0.13m to 2.0m")
        print("-" * 40)
    
    def run(self):
        """Run the CLI application."""
        # Initialize
        if not self.init_recorder():
            print("❌ Failed to initialize. Exiting.")
            return
        
        print("\n💡 Ready! Use the menu to get started.")
        
        try:
            while True:
                self.show_menu()
                
                try:
                    choice = input("\nSelect option (1-9): ").strip()
                    
                    if choice == '1':
                        self.connect_camera()
                    
                    elif choice == '2':
                        self.start_recording()
                        if self.recorder.is_recording:
                            input("Press Enter to stop recording...")
                            self.stop_recording()
                    
                    elif choice == '3':
                        self.stop_recording()
                    
                    elif choice == '4':
                        try:
                            duration = int(input("Enter recording duration in seconds: "))
                            if duration > 0:
                                self.start_recording(duration)
                                # Wait for recording to complete
                                if self.recording_thread:
                                    self.recording_thread.join()
                            else:
                                print("❌ Duration must be positive")
                        except ValueError:
                            print("❌ Invalid duration")
                    
                    elif choice == '5':
                        self.show_status()
                    
                    elif choice == '6':
                        self.list_recordings()
                    
                    elif choice == '7':
                        self.disconnect_camera()
                    
                    elif choice == '8':
                        self.show_help()
                    
                    elif choice == '9':
                        print("\n👋 Exiting...")
                        break
                    
                    else:
                        print("❌ Invalid option. Please select 1-9.")
                
                except KeyboardInterrupt:
                    print("\n\n⚠️ Interrupted by user")
                    if self.recorder and self.recorder.is_recording:
                        print("🔄 Stopping current recording...")
                        self.stop_recording()
                    break
                
                except Exception as e:
                    print(f"❌ Menu error: {e}")
        
        finally:
            # Cleanup
            if self.recorder and self.recorder.is_recording:
                print("🔄 Stopping recording before exit...")
                self.stop_recording()
            
            if self.connected:
                print("🔄 Disconnecting camera...")
                self.disconnect_camera()
            
            print("✅ Cleanup completed. Goodbye!")


def main():
    """Main function."""
    try:
        cli = CLIRecorder()
        cli.run()
    except Exception as e:
        print(f"❌ Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()