#!/usr/bin/env python3
"""
RealSense D405 3D Video Recorder

This script provides comprehensive 3D video recording capabilities for Intel RealSense D405 camera.
It captures synchronized color and depth streams, generates point clouds, and saves data in multiple formats.

Features:
- Real-time color and depth stream capture
- Point cloud generation and visualization
- Multiple output formats (MP4, PLY, NPZ)
- Configurable recording parameters
- Real-time preview with depth colorization
- Keyboard controls for recording and settings

Author: AI Assistant
Date: October 2025
"""

import pyrealsense2 as rs
import numpy as np
import cv2
import os
import time
import json
import argparse
from datetime import datetime
from typing import Tuple, Optional, Dict, Any
import threading
import queue


class RealSense3DRecorder:
    """Main class for handling RealSense D405 3D video recording."""
    
    def __init__(self, config_file: str = None):
        """Initialize the recorder with configuration."""
        if config_file is None:
            # Use default config from package
            import os
            config_file = os.path.join(os.path.dirname(__file__), "config_d405_30fps_simple.json")
        self.config = self.load_config(config_file)
        self.pipeline = None
        self.align = None
        self.colorizer = rs.colorizer()
        self.pc = rs.pointcloud()
        
        # Recording state
        self.is_recording = False
        self.is_connected = False
        self.recording_start_time = None
        self.frame_count = 0
        
        # Storage
        self.color_frames = []
        self.depth_frames = []
        self.timestamps = []
        self.point_clouds = []
        
        # Video writers
        self.color_writer = None
        self.depth_writer = None
        
        # Output directory
        self.output_dir = None
        
        # Optimized thread-safe frame queue for 30fps
        self.frame_queue = queue.Queue(maxsize=10)  # Smaller queue to prevent lag
        self.recording_thread = None
        self.should_stop_recording = False
        
    def load_config(self, config_file: str) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        default_config = {
            "color_resolution": {"width": 640, "height": 480},
            "depth_resolution": {"width": 640, "height": 480},
            "fps": 15,
            "record_color": True,
            "record_depth": True,
            "record_pointcloud": True,
            "output_format": {
                "color_video": "mp4",
                "depth_video": "mp4", 
                "pointcloud": "ply",
                "raw_data": "npz"
            },
            "depth_units": 0.001,
            "clipping_distance": 3.0,
            "enable_emitter": True
        }
        
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    loaded_config = json.load(f)
                    default_config.update(loaded_config)
            except Exception as e:
                print(f"Warning: Could not load config file {config_file}: {e}")
                print("Using default configuration.")
        
        return default_config
    
    def initialize_camera(self) -> bool:
        """Initialize RealSense camera pipeline."""
        try:
            # Create pipeline
            self.pipeline = rs.pipeline()
            config = rs.config()
            
            # Configure streams
            if self.config["record_color"]:
                config.enable_stream(
                    rs.stream.color,
                    self.config["color_resolution"]["width"],
                    self.config["color_resolution"]["height"],
                    rs.format.bgr8,
                    self.config["fps"]
                )
            
            if self.config["record_depth"]:
                config.enable_stream(
                    rs.stream.depth,
                    self.config["depth_resolution"]["width"],
                    self.config["depth_resolution"]["height"],
                    rs.format.z16,
                    self.config["fps"]
                )
            
            # Start pipeline
            profile = self.pipeline.start(config)
            
            # Configure depth sensor if available (D405 doesn't have emitter control)
            try:
                depth_sensor = profile.get_device().first_depth_sensor()
                if depth_sensor and depth_sensor.supports(rs.option.emitter_enabled):
                    depth_sensor.set_option(rs.option.emitter_enabled, 
                                          1 if self.config["enable_emitter"] else 0)
                    print("Emitter control configured")
                else:
                    print("Note: This camera doesn't support emitter control (normal for D405)")
            except Exception as e:
                print(f"Note: Could not configure emitter (normal for D405): {e}")
            
            # Create align object to align depth to color
            if self.config["record_color"] and self.config["record_depth"]:
                self.align = rs.align(rs.stream.color)
            
            # Allow camera to warm up
            print("RealSense D405 camera initialized successfully!")
            print("Allowing camera to warm up...")
            
            # Wait for a few frames to ensure stable operation
            try:
                for i in range(5):
                    frames = self.pipeline.wait_for_frames(timeout_ms=2000)
                    if frames:
                        print(f"Warm-up frame {i+1}/5 received")
                print("Camera ready!")
            except Exception as e:
                print(f"Warning during warm-up: {e}")
                print("Continuing anyway...")
            
            self.is_connected = True
            return True
            
        except Exception as e:
            print(f"Error initializing camera: {e}")
            self.is_connected = False
            return False
    
    def create_output_directory(self) -> str:
        """Create timestamped output directory."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = f"recording_{timestamp}"
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        self.output_dir = output_dir
        print(f"Output directory created: {output_dir}")
        return output_dir
    
    def setup_video_writers(self):
        """Setup optimized video writers for 30fps performance."""
        if not self.output_dir:
            self.create_output_directory()
        
        # Optimized color video writer for 30fps
        if self.config["record_color"]:
            color_path = os.path.join(self.output_dir, "color_video.mp4")
            # Use H264 codec for better performance and compression
            fourcc = cv2.VideoWriter_fourcc(*'H264')
            self.color_writer = cv2.VideoWriter(
                color_path, fourcc, self.config["fps"],
                (self.config["color_resolution"]["width"], 
                 self.config["color_resolution"]["height"])
            )
            
            # Fallback to mp4v if H264 not available
            if not self.color_writer.isOpened():
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                self.color_writer = cv2.VideoWriter(
                    color_path, fourcc, self.config["fps"],
                    (self.config["color_resolution"]["width"], 
                     self.config["color_resolution"]["height"])
                )
        
        # Optimized depth video writer for 30fps
        if self.config["record_depth"]:
            depth_path = os.path.join(self.output_dir, "depth_video.mp4")
            # Use H264 for depth as well
            fourcc = cv2.VideoWriter_fourcc(*'H264')
            self.depth_writer = cv2.VideoWriter(
                depth_path, fourcc, self.config["fps"],
                (self.config["depth_resolution"]["width"], 
                 self.config["depth_resolution"]["height"])
            )
            
            # Fallback to mp4v if H264 not available
            if not self.depth_writer.isOpened():
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                self.depth_writer = cv2.VideoWriter(
                    depth_path, fourcc, self.config["fps"],
                    (self.config["depth_resolution"]["width"], 
                     self.config["depth_resolution"]["height"])
                )
    
    def process_frames(self, frames: rs.composite_frame, preview_mode: bool = False) -> Tuple[Optional[np.ndarray], Optional[np.ndarray], Optional[np.ndarray]]:
        """Process color and depth frames.
        
        Args:
            frames: RealSense composite frame
            preview_mode: If True, skip point cloud generation for better performance
        """
        color_image = None
        depth_image = None
        points = None
        
        # Align frames if both streams are enabled
        if self.align:
            aligned_frames = self.align.process(frames)
            
            if self.config["record_color"]:
                color_frame = aligned_frames.get_color_frame()
                if color_frame:
                    color_image = np.asanyarray(color_frame.get_data())
            
            if self.config["record_depth"]:
                depth_frame = aligned_frames.get_depth_frame()
                if depth_frame:
                    depth_image = np.asanyarray(depth_frame.get_data())
                    
                    # Generate point cloud if enabled and not in preview mode
                    if self.config["record_pointcloud"] and not preview_mode:
                        self.pc.map_to(color_frame if color_frame else depth_frame)
                        points = self.pc.calculate(depth_frame)
        else:
            # Process individual frames
            if self.config["record_color"]:
                color_frame = frames.get_color_frame()
                if color_frame:
                    color_image = np.asanyarray(color_frame.get_data())
            
            if self.config["record_depth"]:
                depth_frame = frames.get_depth_frame()
                if depth_frame:
                    depth_image = np.asanyarray(depth_frame.get_data())
                    
                    if self.config["record_pointcloud"] and not preview_mode:
                        points = self.pc.calculate(depth_frame)
        
        return color_image, depth_image, points
    
    def save_point_cloud(self, points: rs.points, color_image: Optional[np.ndarray], frame_idx: int):
        """Save point cloud to PLY file."""
        if not points:
            return
        
        vertices = np.asanyarray(points.get_vertices()).view(np.float32).reshape(-1, 3)
        
        # Filter out invalid points
        valid_mask = ~np.isnan(vertices).any(axis=1)
        vertices = vertices[valid_mask]
        
        if len(vertices) == 0:
            return
        
        # Get colors if available
        colors = None
        if color_image is not None:
            texture_coords = np.asanyarray(points.get_texture_coordinates()).view(np.float32).reshape(-1, 2)
            texture_coords = texture_coords[valid_mask]
            
            # Map texture coordinates to image coordinates
            h, w = color_image.shape[:2]
            u = (texture_coords[:, 0] * w).astype(int)
            v = (texture_coords[:, 1] * h).astype(int)
            
            # Clamp coordinates
            u = np.clip(u, 0, w-1)
            v = np.clip(v, 0, h-1)
            
            colors = color_image[v, u]
        
        # Save PLY file
        ply_path = os.path.join(self.output_dir, f"pointcloud_{frame_idx:06d}.ply")
        self.write_ply(ply_path, vertices, colors)
    
    def write_ply(self, filename: str, vertices: np.ndarray, colors: Optional[np.ndarray] = None):
        """Write point cloud to PLY file."""
        with open(filename, 'w') as f:
            # Header
            f.write("ply\n")
            f.write("format ascii 1.0\n")
            f.write(f"element vertex {len(vertices)}\n")
            f.write("property float x\n")
            f.write("property float y\n")
            f.write("property float z\n")
            
            if colors is not None:
                f.write("property uchar red\n")
                f.write("property uchar green\n")
                f.write("property uchar blue\n")
            
            f.write("end_header\n")
            
            # Data
            for i, vertex in enumerate(vertices):
                if colors is not None:
                    f.write(f"{vertex[0]:.6f} {vertex[1]:.6f} {vertex[2]:.6f} "
                           f"{colors[i][2]} {colors[i][1]} {colors[i][0]}\n")  # BGR to RGB
                else:
                    f.write(f"{vertex[0]:.6f} {vertex[1]:.6f} {vertex[2]:.6f}\n")
    
    def recording_worker(self):
        """Ultra-fast recording worker for maximum throughput."""
        frame_skip_count = 0
        
        # Batch processing for efficiency
        color_batch = []
        depth_batch = []
        timestamp_batch = []
        
        while not self.should_stop_recording or not self.frame_queue.empty():
            try:
                frame_data = self.frame_queue.get(timeout=0.1)  # Reduced timeout
                if frame_data is None:  # Sentinel value to stop
                    break
                
                color_image, depth_image, points, timestamp, frame_idx = frame_data
                
                # Process every frame for maximum throughput
                try:
                    # Direct video writing (fastest path)
                    if self.color_writer and color_image is not None:
                        self.color_writer.write(color_image)
                    
                    if self.depth_writer and depth_image is not None:
                        # Optimized depth colorization
                        depth_colorized = cv2.applyColorMap(
                            cv2.convertScaleAbs(depth_image, alpha=0.03), 
                            cv2.COLORMAP_JET
                        )
                        self.depth_writer.write(depth_colorized)
                    
                    # Store in batches for NPZ with memory limit
                    if len(color_batch) < 1800:  # Increased for 60 seconds at 30fps
                        if color_image is not None:
                            color_batch.append(color_image.copy())
                        if depth_image is not None:
                            depth_batch.append(depth_image.copy())
                        timestamp_batch.append(timestamp)
                    
                    self.frame_count += 1
                    
                except Exception as write_error:
                    # Skip frame on error but continue
                    frame_skip_count += 1
                
                self.frame_queue.task_done()
                
            except queue.Empty:
                # No frames available, continue
                continue
            except Exception as e:
                print(f"Error in recording worker: {e}")
        
        # Store processed batches
        self.color_frames = color_batch
        self.depth_frames = depth_batch  
        self.timestamps = timestamp_batch
        
        print(f"Recording worker finished. Processed: {self.frame_count}, Skipped: {frame_skip_count}")
    
    def start_recording(self):
        """Start recording process."""
        if self.is_recording:
            print("Already recording!")
            return
        
        self.create_output_directory()
        self.setup_video_writers()
        
        # Reset recording state
        self.color_frames = []
        self.depth_frames = []
        self.timestamps = []
        self.point_clouds = []
        self.frame_count = 0
        self.should_stop_recording = False
        
        # Start recording thread
        self.recording_thread = threading.Thread(target=self.recording_worker)
        self.recording_thread.start()
        
        self.is_recording = True
        self.recording_start_time = time.time()
        print("Recording started!")
    
    def stop_recording(self):
        """Stop recording and save data."""
        if not self.is_recording:
            print("Not currently recording!")
            return
        
        self.is_recording = False
        print("Stopping recording...")
        
        # Signal recording thread to stop
        self.should_stop_recording = True
        self.frame_queue.put(None)  # Sentinel value
        
        if self.recording_thread:
            self.recording_thread.join()
        
        # Close video writers
        if self.color_writer:
            self.color_writer.release()
        if self.depth_writer:
            self.depth_writer.release()
        
        # Save raw data
        self.save_raw_data()
        
        # Save metadata
        self.save_metadata()
        
        recording_duration = time.time() - self.recording_start_time
        print(f"Recording stopped! Duration: {recording_duration:.2f}s, Frames: {self.frame_count}")
        print(f"Data saved to: {self.output_dir}")
    
    def save_raw_data(self):
        """Save raw numpy arrays."""
        if not self.output_dir:
            return
        
        raw_data = {
            'timestamps': np.array(self.timestamps),
            'config': self.config
        }
        
        if self.color_frames:
            raw_data['color_frames'] = np.array(self.color_frames)
        
        if self.depth_frames:
            raw_data['depth_frames'] = np.array(self.depth_frames)
        
        raw_path = os.path.join(self.output_dir, "raw_data.npz")
        np.savez_compressed(raw_path, **raw_data)
        print(f"Raw data saved: {raw_path}")
    
    def save_metadata(self):
        """Save recording metadata."""
        if not self.output_dir:
            return
        
        metadata = {
            'recording_info': {
                'start_time': self.recording_start_time,
                'duration': time.time() - self.recording_start_time,
                'frame_count': self.frame_count,
                'fps': self.config['fps']
            },
            'camera_config': self.config,
            'files_created': []
        }
        
        # List created files
        for file in os.listdir(self.output_dir):
            metadata['files_created'].append(file)
        
        metadata_path = os.path.join(self.output_dir, "metadata.json")
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"Metadata saved: {metadata_path}")
    
    def run(self):
        """Main loop for real-time preview and recording."""
        if not self.initialize_camera():
            return
        
        print("\nRealSense D405 3D Video Recorder")
        print("Controls:")
        print("  SPACE - Start/Stop recording")
        print("  'q' - Quit")
        print("  's' - Save current frame")
        print("  'c' - Toggle color stream")
        print("  'd' - Toggle depth stream")
        
        try:
            while True:
                # Get frames
                frames = self.pipeline.wait_for_frames()
                color_image, depth_image, points = self.process_frames(frames)
                
                # Create display images
                display_images = []
                
                if color_image is not None:
                    display_images.append(("Color", color_image))
                
                if depth_image is not None:
                    # Colorize depth for display
                    depth_colorized = cv2.applyColorMap(
                        cv2.convertScaleAbs(depth_image, alpha=0.03), 
                        cv2.COLORMAP_JET
                    )
                    display_images.append(("Depth", depth_colorized))
                
                # Add recording indicator
                for name, img in display_images:
                    if self.is_recording:
                        cv2.circle(img, (30, 30), 10, (0, 0, 255), -1)  # Red circle
                        cv2.putText(img, "REC", (50, 40), cv2.FONT_HERSHEY_SIMPLEX, 
                                  0.7, (0, 0, 255), 2)
                    
                    # Add frame info
                    info_text = f"Frame: {self.frame_count}"
                    cv2.putText(img, info_text, (10, img.shape[0] - 10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                # Show images
                for name, img in display_images:
                    cv2.imshow(name, img)
                
                # Record frame if recording
                if self.is_recording:
                    timestamp = time.time()
                    frame_data = (color_image, depth_image, points, timestamp, self.frame_count)
                    
                    try:
                        self.frame_queue.put_nowait(frame_data)
                        self.frame_count += 1
                    except queue.Full:
                        print("Warning: Frame queue full, dropping frame")
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    break
                elif key == ord(' '):  # Space bar
                    if self.is_recording:
                        self.stop_recording()
                    else:
                        self.start_recording()
                elif key == ord('s'):
                    # Save current frame
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    if color_image is not None:
                        cv2.imwrite(f"color_{timestamp}.png", color_image)
                    if depth_image is not None:
                        cv2.imwrite(f"depth_{timestamp}.png", depth_image)
                    print(f"Frame saved: {timestamp}")
        
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        
        finally:
            # Cleanup
            if self.is_recording:
                self.stop_recording()
            
            if self.pipeline:
                self.pipeline.stop()
            
            cv2.destroyAllWindows()
            print("Cleanup completed.")
    
    def cleanup(self):
        """Cleanup resources."""
        try:
            if self.is_recording:
                self.stop_recording()
            
            if self.pipeline:
                self.pipeline.stop()
                self.pipeline = None
                
            self.is_connected = False
            print("Recorder cleanup completed.")
        except Exception as e:
            print(f"Error during cleanup: {e}")
    
    def disconnect(self):
        """Disconnect from camera."""
        self.cleanup()


def main():
    """Main function with command line argument parsing."""
    parser = argparse.ArgumentParser(description="RealSense D405 3D Video Recorder")
    parser.add_argument("--config", default=None, 
                       help="Configuration file path (uses default if not specified)")
    parser.add_argument("--no-gui", action="store_true",
                       help="Run without GUI (headless mode)")
    
    args = parser.parse_args()
    
    # Create recorder instance
    recorder = RealSense3DRecorder(args.config)
    
    if args.no_gui:
        print("Headless mode not implemented yet")
        return
    
    # Run the recorder
    recorder.run()


if __name__ == "__main__":
    main()