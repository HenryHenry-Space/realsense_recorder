#!/usr/bin/env python3
"""
Qt GUI for RealSense D405 - Enhanced with Video Preview and Playback
Clean, working version.
"""

import sys
import os
import time
import threading
import queue
from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                              QWidget, QPushButton, QLabel, QTextEdit, QGroupBox,
                              QMessageBox, QFileDialog, QProgressBar, QFrame,
                              QGridLayout, QComboBox)
from PySide6.QtCore import QTimer, Signal, QThread, QObject, Qt
from PySide6.QtGui import QFont, QPixmap, QImage
import cv2
import numpy as np

from .core import RealSense3DRecorder


class VideoDisplayWidget(QLabel):
    """Widget for displaying video frames."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(640, 480)
        self.setStyleSheet("""
            QLabel {
                border: 2px solid #555555;
                border-radius: 5px;
                background-color: #1e1e1e;
                color: #888888;
            }
        """)
        self.setAlignment(Qt.AlignCenter)
        self.setText("📷 No Video Signal\n\nConnect camera to see video")
        self.setScaledContents(True)
        
    def display_frame(self, frame):
        """Display a frame in the widget."""
        try:
            if frame is not None and frame.size > 0:
                height, width = frame.shape[:2]
                
                if len(frame.shape) == 3:  # Color frame
                    bytes_per_line = 3 * width
                    q_image = QImage(frame.data, width, height, bytes_per_line, QImage.Format_RGB888)
                else:  # Grayscale frame
                    bytes_per_line = width
                    q_image = QImage(frame.data, width, height, bytes_per_line, QImage.Format_Grayscale8)
                
                pixmap = QPixmap.fromImage(q_image)
                scaled_pixmap = pixmap.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.setPixmap(scaled_pixmap)
                
        except Exception as e:
            print(f"Display error: {e}")
            self.setText(f"❌ Display Error\n\n{str(e)}")
    
    def clear_display(self):
        """Clear the display."""
        self.clear()
        self.setText("📷 No Video Signal\n\nConnect camera to see video")


class StopRecordingWorker(QThread):
    """Worker thread for stopping recording without blocking GUI."""
    finished = Signal(str)  # output_dir
    error = Signal(str)
    progress = Signal(str)  # progress messages
    
    def __init__(self, recorder):
        super().__init__()
        self.recorder = recorder
        # Initialize CUDA acceleration
        try:
            from .cuda_utils import CudaAcceleratedOperations
            self.cuda_ops = CudaAcceleratedOperations()
            self.progress.emit("🚀 CUDA acceleration enabled")
        except ImportError:
            self.cuda_ops = None
            self.progress.emit("⚠️ CUDA not available, using CPU optimization")
    
    def run(self):
        """Stop recording in background thread with progress feedback."""
        try:
            if hasattr(self.recorder, 'is_recording') and self.recorder.is_recording:
                import time
                start_time = time.time()
                
                # Step 1: Stop recording flag and join thread with timeout
                self.progress.emit("⏹️ Stopping capture...")
                self.recorder.is_recording = False
                self.recorder.should_stop_recording = True
                
                # Clear the frame queue to prevent thread from processing remaining frames
                self.progress.emit("🗑️ Clearing frame queue...")
                try:
                    while not self.recorder.frame_queue.empty():
                        self.recorder.frame_queue.get_nowait()
                except:
                    pass
                
                # Send multiple sentinel values to ensure thread stops
                for _ in range(5):
                    try:
                        self.recorder.frame_queue.put_nowait(None)
                    except:
                        pass
                
                # Join with timeout - don't wait forever
                if self.recorder.recording_thread:
                    self.progress.emit("⏳ Waiting for recording thread (max 5 seconds)...")
                    self.recorder.recording_thread.join(timeout=5.0)
                    
                    # Force terminate if still alive
                    if self.recorder.recording_thread.is_alive():
                        self.progress.emit("🔥 Force stopping recording thread...")
                        # Force stop by clearing critical attributes
                        try:
                            self.recorder.recording_thread = None
                        except:
                            pass
                
                step1_time = time.time() - start_time
                
                # Step 2: Close video writers
                self.progress.emit("📹 Finalizing videos...")
                if self.recorder.color_writer:
                    self.recorder.color_writer.release()
                if self.recorder.depth_writer:
                    self.recorder.depth_writer.release()
                step2_time = time.time() - start_time - step1_time
                
                # Step 3: Save raw data with acceleration
                self.progress.emit("💾 Saving raw data with acceleration...")
                raw_start = time.time()
                if self.cuda_ops:
                    self.save_raw_data_accelerated()
                else:
                    self.recorder.save_raw_data()
                step3_time = time.time() - raw_start
                
                # Step 4: Save metadata
                self.progress.emit("📝 Saving metadata...")
                self.recorder.save_metadata()
                step4_time = time.time() - raw_start - step3_time
                
                total_time = time.time() - start_time
                self.progress.emit(f"⏱️ Timing: Capture stop: {step1_time:.1f}s, Videos: {step2_time:.1f}s, Raw data: {step3_time:.1f}s, Metadata: {step4_time:.1f}s")
                
                output_dir = getattr(self.recorder, 'output_dir', 'Unknown')
                self.finished.emit(output_dir)
            else:
                self.finished.emit("No recording to stop")
        except Exception as e:
            self.error.emit(str(e))
    
    def save_raw_data_accelerated(self):
        """Save raw data with CUDA acceleration and optimization."""
        import os
        import numpy as np
        
        if not self.recorder.output_dir:
            return
        
        self.progress.emit("🔄 Preparing data arrays...")
        
        # Prepare data dictionary with acceleration
        raw_data = {
            'timestamps': np.array(self.recorder.timestamps),
            'config': self.recorder.config
        }
        
        # Use CUDA acceleration for large array operations
        if self.recorder.color_frames:
            self.progress.emit("🎨 Processing color frames...")
            if self.cuda_ops:
                raw_data['color_frames'] = self.cuda_ops.accelerated_array_conversion(self.recorder.color_frames)
            else:
                raw_data['color_frames'] = np.array(self.recorder.color_frames)
        
        if self.recorder.depth_frames:
            self.progress.emit("📏 Processing depth frames...")
            if self.cuda_ops:
                raw_data['depth_frames'] = self.cuda_ops.accelerated_array_conversion(self.recorder.depth_frames)
            else:
                raw_data['depth_frames'] = np.array(self.recorder.depth_frames)
        
        # Save with optimized compression
        self.progress.emit("💾 Compressing and saving...")
        raw_path = os.path.join(self.recorder.output_dir, "raw_data.npz")
        
        # Use uncompressed format for speed, or compressed if specified
        try:
            # Try compressed first (slower but smaller files)
            np.savez_compressed(raw_path, **raw_data)
            self.progress.emit("✅ Compressed NPZ saved")
        except Exception as e:
            # Fallback to uncompressed (faster)
            self.progress.emit(f"⚠️ Compression failed ({e}), using uncompressed...")
            raw_path = raw_path.replace('.npz', '_uncompressed.npz')
            np.savez(raw_path, **raw_data)
        
        self.progress.emit(f"✅ Raw data saved: {raw_path}")


class CameraWorker(QThread):
    """Worker thread for camera operations."""
    
    frame_ready = Signal(np.ndarray, np.ndarray)  # RGB frame, depth frame
    log_message = Signal(str)
    error_occurred = Signal(str)
    
    def __init__(self, recorder):
        super().__init__()
        self.recorder = recorder
        self.running = True
        self.error_count = 0
        self.max_errors = 5
        self.health_check_counter = 0
        self.last_successful_frame = time.time()
    
    def run(self):
        """Run camera loop."""
        self.log_message.emit("📷 Camera loop started")
        
        while self.running and hasattr(self.recorder, 'is_connected') and self.recorder.is_connected:
            try:
                if hasattr(self.recorder, 'pipeline') and self.recorder.pipeline:
                    try:
                        # Adaptive timeout based on fps - shorter for higher fps
                        camera_fps = getattr(self.recorder, 'config', {}).get('fps', 15)
                        timeout_ms = max(100, int(2000 / camera_fps))  # 2x frame interval, min 100ms
                        frames = self.recorder.pipeline.wait_for_frames(timeout_ms=timeout_ms)
                        
                        # Process frames with better error handling
                        try:
                            # Use preview mode for GUI (skip point clouds for performance)
                            preview_mode = not (hasattr(self.recorder, 'is_recording') and self.recorder.is_recording)
                            color_image, depth_image, points = self.recorder.process_frames(frames, preview_mode=preview_mode)
                            self.error_count = 0  # Reset error count on success
                            self.last_successful_frame = time.time()  # Update health check
                        except Exception as e:
                            self.error_count += 1
                            
                            # Smart error handling based on error type
                            error_str = str(e).lower()
                            if "processing block" in error_str or "execution of the processing block" in error_str:
                                # This is the common RealSense processing block error
                                # Only log once per session to avoid spam
                                if not hasattr(self, 'processing_block_warning_logged'):
                                    self.processing_block_warning_logged = True
                                    self.log_message.emit("⚠️ RealSense processing block issue detected - suppressing further warnings")
                                # Don't increment error count for this specific error
                                # Just continue with minimal delay and no logging
                                self.msleep(50)  # Very short pause
                                continue
                            else:
                                # Other errors - handle normally
                                if self.error_count <= self.max_errors:
                                    self.log_message.emit(f"⚠️ Frame error #{self.error_count}: {str(e)[:50]}...")
                                elif self.error_count == self.max_errors + 1:
                                    self.log_message.emit("⚠️ Too many frame errors - suppressing messages")
                                self.msleep(200)  # Longer pause for other errors
                            
                            # Reset counter if too many errors to prevent permanent lockup
                            if self.error_count > 30:
                                self.log_message.emit("🔄 Resetting error counter - attempting recovery")
                                self.error_count = 0
                                self.msleep(1000)  # Longer recovery pause
                            
                            continue
                        
                        if color_image is not None:
                            # Convert BGR to RGB for Qt
                            color_rgb = cv2.cvtColor(color_image, cv2.COLOR_BGR2RGB)
                            self.frame_ready.emit(color_rgb, depth_image)
                            
                            # Optimized recording queue for 30fps
                            if hasattr(self.recorder, 'is_recording') and self.recorder.is_recording:
                                timestamp = time.time()
                                frame_idx = getattr(self.recorder, 'frame_count', 0)
                                
                                frame_data = (color_image, depth_image, points, timestamp, frame_idx)
                                try:
                                    # Non-blocking put for 30fps performance
                                    self.recorder.frame_queue.put_nowait(frame_data)
                                except queue.Full:
                                    # Queue full - this is normal at 30fps, drop frame
                                    pass
                                except Exception:
                                    # Other errors, skip frame but continue
                                    pass
                        
                        # Optimized sleep for 30fps - minimal delay
                        camera_fps = getattr(self.recorder, 'config', {}).get('fps', 15)
                        if camera_fps >= 30:
                            # For 30fps, minimal sleep to maximize frame rate
                            self.msleep(1)  # Just 1ms to yield CPU
                        else:
                            # For lower fps, use standard adaptive sleep
                            target_interval_ms = int(1000 / camera_fps)
                            sleep_time = max(10, target_interval_ms - 10)
                            self.msleep(sleep_time)
                        
                        # Check for stop signal during sleep
                        if not self.running:
                            break
                        
                        # Health check every 100 loops (roughly every 6-10 seconds)
                        self.health_check_counter += 1
                        if self.health_check_counter >= 100:
                            self.health_check_counter = 0
                            current_time = time.time()
                            if current_time - self.last_successful_frame > 30:  # 30 seconds without success
                                self.log_message.emit("⚠️ No successful frames for 30s - attempting recovery")
                                # Force a longer pause to allow system recovery
                                self.msleep(2000)
                                self.error_count = 0  # Reset error count
                                self.last_successful_frame = current_time
                    
                    except Exception as e:
                        error_msg = str(e).lower()
                        if "frame didn't arrive within" in error_msg:
                            # Frame timeout - continue but slower
                            self.msleep(300)
                            continue
                        elif "wait_for_frames cannot be called before start" in error_msg:
                            # Pipeline stopped - exit gracefully
                            break
                        elif "processing block" in error_msg or "execution" in error_msg:
                            # Processing block error - log but continue
                            self.log_message.emit(f"⚠️ Processing block issue, continuing...")
                            self.msleep(500)
                            continue
                        else:
                            # Other errors - log and continue with reduced frequency
                            self.log_message.emit(f"⚠️ Camera issue: {e}")
                            self.msleep(1000)
                            continue
                            
            except Exception as e:
                self.error_occurred.emit(str(e))
                break
        
        self.log_message.emit("📷 Camera loop stopped")
    
    def stop(self):
        """Stop the worker thread."""
        self.running = False
        # Force thread termination if needed
        if self.isRunning():
            self.quit()
            if not self.wait(2000):  # Wait up to 2 seconds
                self.log_message.emit("⚠️ Force terminating camera thread")
                self.terminate()  # Force terminate if still running


class RealSenseGUI(QMainWindow):
    """Main GUI window."""
    
    def __init__(self):
        super().__init__()
        
        # Initialize recorder and state
        self.recorder = None
        self.camera_worker = None
        self.recording_timer = QTimer()
        self.recording_start_time = None
        
        # Playback system
        self.playback_timer = QTimer()
        self.playback_frames = None
        self.playback_frame_index = 0
        
        # State flags
        self.preview_enabled = False
        self.recording_active = False
        self.playback_active = False
        
        # Initialize UI and recorder
        self.init_ui()
        self.init_recorder()
        self.setup_shortcuts()
        
        # Setup timers
        self.recording_timer.timeout.connect(self.update_recording_time)
        self.playback_timer.timeout.connect(self.update_playback_frame)
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("🎥 RealSense D405 3D Video Recorder")
        self.setGeometry(100, 100, 1000, 700)
        
        # Dark theme
        self.setStyleSheet("""
            QMainWindow { background-color: #2b2b2b; color: #ffffff; }
            QGroupBox { 
                font-weight: bold; border: 2px solid #555555; border-radius: 5px; 
                margin-top: 10px; padding-top: 10px; background-color: #353535; 
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 10px 0 10px; }
            QPushButton { 
                background-color: #4a90e2; border: none; border-radius: 5px; 
                padding: 10px; font-weight: bold; color: white; min-height: 30px; 
            }
            QPushButton:hover { background-color: #357abd; }
            QPushButton:disabled { background-color: #666666; color: #999999; }
            QLabel { color: #ffffff; padding: 5px; }
            QTextEdit { 
                background-color: #1e1e1e; color: #ffffff; border: 1px solid #555555; 
                border-radius: 5px; font-family: 'Courier New', monospace; 
            }
        """)
        
        # Central widget with horizontal layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # Left panel for video
        left_panel = QVBoxLayout()
        
        # Title
        title = QLabel("🎥 RealSense D405 3D Video Recorder")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 16, QFont.Bold))
        left_panel.addWidget(title)
        
        # Video display
        self.video_display = VideoDisplayWidget()
        left_panel.addWidget(self.video_display)
        
        # Video controls
        controls_frame = QFrame()
        controls_layout = QHBoxLayout(controls_frame)
        
        self.preview_button = QPushButton("📷 Start Preview")
        self.preview_button.clicked.connect(self.toggle_preview)
        self.preview_button.setEnabled(False)
        self.preview_button.setStyleSheet("QPushButton { background-color: #16a085; }")
        controls_layout.addWidget(self.preview_button)
        
        self.view_mode = QComboBox()
        self.view_mode.addItems(["Color", "Depth", "Both"])
        controls_layout.addWidget(QLabel("View:"))
        controls_layout.addWidget(self.view_mode)
        
        left_panel.addWidget(controls_frame)
        
        # Right panel for controls
        right_panel = QVBoxLayout()
        
        # Connection group
        self.create_connection_group(right_panel)
        
        # Recording group
        self.create_recording_group(right_panel)
        
        # Playback group
        self.create_playback_group(right_panel)
        
        # Log group
        self.create_log_group(right_panel)
        
        # Add panels to main layout
        left_widget = QWidget()
        left_widget.setLayout(left_panel)
        right_widget = QWidget()
        right_widget.setLayout(right_panel)
        right_widget.setMaximumWidth(400)
        
        main_layout.addWidget(left_widget, 2)
        main_layout.addWidget(right_widget, 1)
    
    def create_connection_group(self, parent_layout):
        """Create connection controls."""
        group = QGroupBox("📡 Camera Connection")
        layout = QVBoxLayout(group)
        
        self.status_label = QLabel("Status: Not Connected")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        
        self.connect_button = QPushButton("🔌 Connect Camera")
        self.connect_button.clicked.connect(self.toggle_connection)
        self.connect_button.setStyleSheet("QPushButton { background-color: #27ae60; }")
        layout.addWidget(self.connect_button)
        
        parent_layout.addWidget(group)
    
    def create_recording_group(self, parent_layout):
        """Create recording controls."""
        group = QGroupBox("🎬 Recording")
        layout = QVBoxLayout(group)
        
        self.recording_status = QLabel("Recording: Stopped")
        self.recording_status.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.recording_status)
        
        self.recording_time = QLabel("Duration: 00:00")
        self.recording_time.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.recording_time)
        
        # Recording buttons layout
        record_buttons = QHBoxLayout()
        
        self.record_button = QPushButton("🔴 Start Recording")
        self.record_button.clicked.connect(self.toggle_recording)
        self.record_button.setEnabled(False)
        self.record_button.setStyleSheet("QPushButton { background-color: #e74c3c; }")
        record_buttons.addWidget(self.record_button)
        
        # Emergency stop button
        self.emergency_stop_button = QPushButton("🚨 Force Stop")
        self.emergency_stop_button.clicked.connect(self.emergency_stop_recording)
        self.emergency_stop_button.setEnabled(False)
        self.emergency_stop_button.setStyleSheet("QPushButton { background-color: #c0392b; font-size: 10px; }")
        record_buttons.addWidget(self.emergency_stop_button)
        
        layout.addLayout(record_buttons)
        
        parent_layout.addWidget(group)
    
    def create_playback_group(self, parent_layout):
        """Create playback controls."""
        group = QGroupBox("🎬 Playback")
        layout = QVBoxLayout(group)
        
        self.recording_selector = QComboBox()
        layout.addWidget(QLabel("Recordings:"))
        layout.addWidget(self.recording_selector)
        
        buttons_layout = QHBoxLayout()
        
        self.play_button = QPushButton("▶️ Play")
        self.play_button.clicked.connect(self.play_recording)
        self.play_button.setStyleSheet("QPushButton { background-color: #2ecc71; }")
        buttons_layout.addWidget(self.play_button)
        
        self.stop_button = QPushButton("⏹️ Stop")
        self.stop_button.clicked.connect(self.stop_playback)
        self.stop_button.setStyleSheet("QPushButton { background-color: #e74c3c; }")
        self.stop_button.setEnabled(False)
        buttons_layout.addWidget(self.stop_button)
        
        layout.addLayout(buttons_layout)
        
        # Second row of buttons
        buttons_layout2 = QHBoxLayout()
        
        refresh_button = QPushButton("🔄 Refresh")
        refresh_button.clicked.connect(self.refresh_recordings)
        refresh_button.setStyleSheet("QPushButton { background-color: #f39c12; }")
        buttons_layout2.addWidget(refresh_button)
        
        open_folder_button = QPushButton("📂 Open")
        open_folder_button.clicked.connect(self.open_recordings_folder)
        open_folder_button.setStyleSheet("QPushButton { background-color: #9b59b6; }")
        buttons_layout2.addWidget(open_folder_button)
        
        layout.addLayout(buttons_layout2)
        parent_layout.addWidget(group)
    
    def create_log_group(self, parent_layout):
        """Create log display."""
        group = QGroupBox("📝 Log")
        layout = QVBoxLayout(group)
        
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(150)
        self.log_text.setReadOnly(True)
        layout.addWidget(self.log_text)
        
        clear_button = QPushButton("🗑️ Clear")
        clear_button.clicked.connect(self.clear_log)
        clear_button.setStyleSheet("QPushButton { background-color: #7f8c8d; }")
        layout.addWidget(clear_button)
        
        parent_layout.addWidget(group)
        
        self.log_message("🚀 Qt GUI initialized")
    
    def setup_shortcuts(self):
        """Setup keyboard shortcuts."""
        try:
            from PySide6.QtGui import QShortcut, QKeySequence
            
            # Emergency stop shortcut: Ctrl+Alt+S
            emergency_shortcut = QShortcut(QKeySequence("Ctrl+Alt+S"), self)
            emergency_shortcut.activated.connect(self.emergency_stop_recording)
            
            self.log_message("⌨️ Emergency stop shortcut: Ctrl+Alt+S")
        except (ImportError, AttributeError) as e:
            self.log_message(f"⚠️ Could not setup keyboard shortcuts: {e}")
    
    def create_camera_group(self, parent_layout):
        """Create camera controls."""
        group = QGroupBox("📷 Camera")
        layout = QVBoxLayout(group)
        
        self.status_label = QLabel("Status: Disconnected")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        
        self.connect_button = QPushButton("🔌 Connect Camera")
        self.connect_button.clicked.connect(self.toggle_connection)
        self.connect_button.setStyleSheet("QPushButton { background-color: #27ae60; }")
        layout.addWidget(self.connect_button)
        
        parent_layout.addWidget(group)
    
    def init_recorder(self):
        """Initialize the recorder."""
        try:
            self.recorder = RealSense3DRecorder()  # Uses default 30fps config
            
            # Fast stop optimization integrated in core recorder
            
            self.log_message("✅ Recorder initialized with 30fps config")
        except Exception as e:
            self.recorder = RealSense3DRecorder()
            self.log_message(f"⚠️ Using default config: {e}")
    
    def log_message(self, message):
        """Add message to log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] {message}"
        self.log_text.append(formatted)
        print(formatted)
    
    def clear_log(self):
        """Clear log."""
        self.log_text.clear()
        self.log_message("📝 Log cleared")
    
    def toggle_connection(self):
        """Toggle camera connection."""
        if hasattr(self.recorder, 'is_connected') and self.recorder.is_connected:
            self.disconnect_camera()
        else:
            self.connect_camera()
    
    def connect_camera(self):
        """Connect to camera."""
        try:
            self.connect_button.setText("Connecting...")
            self.connect_button.setEnabled(False)
            
            if self.recorder.initialize_camera():
                self.status_label.setText("Status: Connected ✅")
                self.connect_button.setText("🔌 Disconnect")
                self.connect_button.setStyleSheet("QPushButton { background-color: #e67e22; }")
                self.record_button.setEnabled(True)
                self.preview_button.setEnabled(True)
                self.emergency_stop_button.setEnabled(True)
                
                # Start camera worker
                self.start_camera_worker()
                
                self.log_message("✅ Camera connected")
                self.refresh_recordings()
            else:
                self.status_label.setText("Status: Connection Failed ❌")
                self.log_message("❌ Camera connection failed")
                QMessageBox.critical(self, "Connection Error", "Could not connect to RealSense camera")
                
        except Exception as e:
            self.log_message(f"❌ Connection error: {e}")
        finally:
            self.connect_button.setEnabled(True)
    
    def disconnect_camera(self):
        """Disconnect camera."""
        try:
            self.stop_camera_worker()
            self.recorder.disconnect()
            
            self.status_label.setText("Status: Not Connected")
            self.connect_button.setText("🔌 Connect Camera")
            self.connect_button.setStyleSheet("QPushButton { background-color: #27ae60; }")
            self.record_button.setEnabled(False)
            self.preview_button.setEnabled(False)
            self.emergency_stop_button.setEnabled(False)
            
            self.preview_enabled = False
            self.recording_active = False
            self.video_display.clear_display()
            
            self.log_message("✅ Camera disconnected")
            
        except Exception as e:
            self.log_message(f"❌ Disconnect error: {e}")
    
    def start_camera_worker(self):
        """Start camera processing thread."""
        if self.camera_worker and self.camera_worker.isRunning():
            return
        
        self.camera_worker = CameraWorker(self.recorder)
        self.camera_worker.frame_ready.connect(self.display_frame)
        self.camera_worker.log_message.connect(self.log_message)
        self.camera_worker.error_occurred.connect(self.on_camera_error)
        self.camera_worker.start()
    
    def stop_camera_worker(self):
        """Stop camera processing thread."""
        if self.camera_worker:
            self.camera_worker.stop()
            self.camera_worker.wait(3000)
            self.camera_worker = None
    
    def toggle_preview(self):
        """Toggle preview display."""
        if self.preview_enabled:
            self.preview_enabled = False
            self.preview_button.setText("📷 Start Preview")
            self.preview_button.setStyleSheet("QPushButton { background-color: #16a085; }")
            self.video_display.clear_display()
            self.log_message("📷 Preview disabled")
        else:
            self.preview_enabled = True
            self.preview_button.setText("📷 Stop Preview")
            self.preview_button.setStyleSheet("QPushButton { background-color: #e67e22; }")
            self.log_message("📷 Preview enabled")
    
    def display_frame(self, color_frame, depth_frame):
        """Display camera frame."""
        if not self.preview_enabled:
            return
        
        try:
            view_mode = self.view_mode.currentText()
            
            if view_mode == "Color":
                self.video_display.display_frame(color_frame)
            elif view_mode == "Depth":
                depth_colormap = cv2.applyColorMap(
                    cv2.convertScaleAbs(depth_frame, alpha=0.03), 
                    cv2.COLORMAP_JET
                )
                depth_rgb = cv2.cvtColor(depth_colormap, cv2.COLOR_BGR2RGB)
                self.video_display.display_frame(depth_rgb)
            elif view_mode == "Both":
                color_small = cv2.resize(color_frame, (320, 240))
                depth_colormap = cv2.applyColorMap(
                    cv2.convertScaleAbs(depth_frame, alpha=0.03), 
                    cv2.COLORMAP_JET
                )
                depth_rgb = cv2.cvtColor(depth_colormap, cv2.COLOR_BGR2RGB)
                depth_small = cv2.resize(depth_rgb, (320, 240))
                combined = np.hstack((color_small, depth_small))
                self.video_display.display_frame(combined)
        except Exception:
            pass  # Skip frame on error
    
    def toggle_recording(self):
        """Toggle recording with safety checks."""
        try:
            # Check actual recorder state as well as our state flag
            recorder_is_recording = hasattr(self.recorder, 'is_recording') and self.recorder.is_recording
            
            if self.recording_active or recorder_is_recording:
                # Force stop recording
                self.log_message("🛑 Stopping recording...")
                self.stop_recording()
            else:
                # Start recording
                if not hasattr(self.recorder, 'is_connected') or not self.recorder.is_connected:
                    self.log_message("❌ Connect camera first to start recording")
                    return
                self.start_recording()
                
        except Exception as e:
            self.log_message(f"❌ Toggle recording error: {e}")
            # Safety fallback - ensure UI shows stopped state
            self.recording_active = False
            self.recording_status.setText("Recording: Stopped")
            self.record_button.setText("🔴 Start Recording")
            self.record_button.setStyleSheet("QPushButton { background-color: #e74c3c; }")
    
    def start_recording(self):
        """Start recording."""
        try:
            self.recorder.start_recording()
            self.recording_active = True
            self.recording_start_time = time.time()
            
            self.recording_status.setText("Recording: Active 🔴")
            self.record_button.setText("⏹️ Stop Recording")
            self.record_button.setStyleSheet("QPushButton { background-color: #95a5a6; }")
            self.emergency_stop_button.setEnabled(True)
            
            # Ensure the camera worker knows about recording state
            if self.camera_worker:
                self.log_message("🔄 Camera worker updated for recording mode")
            
            self.recording_timer.start(1000)
            self.log_message("🔴 Recording started")
            
        except Exception as e:
            self.log_message(f"❌ Recording error: {e}")
    
    def stop_recording(self):
        """Stop recording - non-blocking version."""
        try:
            # Immediately update UI to show stopping state
            self.recording_status.setText("Recording: ⏹️ Stopping...")
            self.record_button.setText("⏳ Stopping...")
            self.record_button.setEnabled(False)
            self.emergency_stop_button.setEnabled(True)  # Keep emergency stop available
            
            # Stop timer immediately
            self.recording_timer.stop()
            self.recording_active = False
            
            self.log_message("🛑 Stopping recording - saving data...")
            
            # Create worker thread for stopping process
            self.stop_worker = StopRecordingWorker(self.recorder)
            self.stop_worker.finished.connect(self.on_stop_completed)
            self.stop_worker.error.connect(self.on_stop_error)
            self.stop_worker.progress.connect(self.on_stop_progress)
            self.stop_worker.start()
            
        except Exception as e:
            self.log_message(f"❌ Stop recording error: {e}")
            self.reset_recording_ui()
    
    def on_stop_completed(self, output_dir):
        """Called when recording stop is completed."""
        try:
            self.log_message(f"✅ Recording stopped and saved to: {output_dir}")
            self.reset_recording_ui()
            self.refresh_recordings()
        except Exception as e:
            self.log_message(f"❌ Stop completion error: {e}")
            self.reset_recording_ui()
    
    def on_stop_error(self, error_msg):
        """Called when recording stop encounters an error."""
        self.log_message(f"❌ Stop recording error: {error_msg}")
        self.reset_recording_ui()
    
    def on_stop_progress(self, progress_msg):
        """Called to update stop progress."""
        self.log_message(progress_msg)
        # Update the status to show current step
        if "Saving raw data" in progress_msg:
            self.recording_status.setText("Recording: 💾 Saving raw data...")
        elif "Finalizing videos" in progress_msg:
            self.recording_status.setText("Recording: 📹 Finalizing videos...")
        elif "metadata" in progress_msg:
            self.recording_status.setText("Recording: 📝 Saving metadata...")
    
    def reset_recording_ui(self):
        """Reset recording UI to normal state."""
        self.recording_active = False
        self.recording_status.setText("Recording: Stopped")
        self.record_button.setText("🔴 Start Recording")
        self.record_button.setStyleSheet("QPushButton { background-color: #e74c3c; }")
        self.record_button.setEnabled(True)
        self.emergency_stop_button.setEnabled(False)
        self.recording_time.setText("Duration: 00:00")
    
    def update_recording_time(self):
        """Update recording duration and check recording state."""
        if self.recording_start_time and self.recording_active:
            duration = time.time() - self.recording_start_time
            minutes, seconds = divmod(int(duration), 60)
            self.recording_time.setText(f"Duration: {minutes:02d}:{seconds:02d}")
            
            # Safety check - verify recorder is still actually recording
            if hasattr(self.recorder, 'is_recording') and not self.recorder.is_recording:
                self.log_message("⚠️ Recording stopped unexpectedly - updating UI")
                self.recording_active = False
                self.recording_status.setText("Recording: Stopped")
                self.record_button.setText("🔴 Start Recording")
                self.record_button.setStyleSheet("QPushButton { background-color: #e74c3c; }")
                self.recording_timer.stop()
    
    def refresh_recordings(self):
        """Refresh recordings list."""
        try:
            self.recording_selector.clear()
            recordings = [d for d in os.listdir('.') if d.startswith('recording_') and os.path.isdir(d)]
            recordings.sort(reverse=True)
            
            if recordings:
                for recording in recordings:
                    self.recording_selector.addItem(recording)
                self.log_message(f"🔄 Found {len(recordings)} recordings")
            else:
                self.recording_selector.addItem("No recordings found")
                
        except Exception as e:
            self.log_message(f"❌ Refresh error: {e}")
    
    def play_recording(self):
        """Start playing selected recording as video."""
        selected = self.recording_selector.currentText()
        if not selected or selected == "No recordings found":
            self.log_message("❌ No recording selected")
            return
        
        try:
            # Stop current playback if running
            self.stop_playback()
            
            # Load recording data
            data_file = os.path.join(selected, 'raw_data.npz')
            if os.path.exists(data_file):
                data = np.load(data_file, allow_pickle=True)
                if 'color_frames' in data and len(data['color_frames']) > 0:
                    self.playback_frames = data['color_frames']
                    self.playback_frame_index = 0
                    self.playback_active = True
                    
                    # Update UI
                    self.play_button.setEnabled(False)
                    self.stop_button.setEnabled(True)
                    
                    # Start playback timer based on recorded fps
                    fps = getattr(self.recorder, 'config', {}).get('fps', 15)
                    interval_ms = int(1000 / fps)
                    self.playback_timer.start(interval_ms)
                    
                    self.log_message(f"▶️ Playing {selected} ({len(self.playback_frames)} frames)")
                else:
                    self.log_message("❌ No color frames in recording")
            else:
                self.log_message("❌ Recording data file not found")
                
        except Exception as e:
            self.log_message(f"❌ Playback error: {e}")
    
    def stop_playback(self):
        """Stop video playback."""
        if self.playback_active:
            self.playback_timer.stop()
            self.playback_active = False
            self.playback_frames = None
            self.playback_frame_index = 0
            
            # Update UI
            self.play_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            
            # Clear display
            self.video_display.clear_display()
            self.log_message("⏹️ Playback stopped")
    
    def update_playback_frame(self):
        """Update playback with next frame."""
        if not self.playback_active or self.playback_frames is None:
            return
        
        try:
            if self.playback_frame_index < len(self.playback_frames):
                frame = self.playback_frames[self.playback_frame_index]
                
                # Convert frame to RGB and display
                if len(frame.shape) == 3:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    self.video_display.display_frame(frame_rgb)
                
                self.playback_frame_index += 1
            else:
                # Playback finished
                self.log_message("🏁 Playback completed")
                self.stop_playback()
                
        except Exception as e:
            self.log_message(f"❌ Playback frame error: {e}")
            self.stop_playback()
    
    def open_recordings_folder(self):
        """Open recordings folder in file manager."""
        try:
            import subprocess
            import platform
            
            current_dir = os.getcwd()
            
            system = platform.system()
            if system == "Linux":
                subprocess.run(['xdg-open', current_dir])
            elif system == "Windows":
                subprocess.run(['explorer', current_dir])
            elif system == "Darwin":  # macOS
                subprocess.run(['open', current_dir])
            
            self.log_message(f"📂 Opened recordings folder")
            
        except Exception as e:
            self.log_message(f"❌ Could not open folder: {e}")
    
    def emergency_stop_recording(self):
        """Emergency stop recording - bypasses normal checks."""
        try:
            self.log_message("🚨 EMERGENCY STOP ACTIVATED!")
            
            # Stop recording timer immediately  
            if hasattr(self, 'recording_timer'):
                self.recording_timer.stop()
            
            # Force stop recorder with multiple approaches
            if self.recorder:
                # Method 1: Set stop flags
                if hasattr(self.recorder, 'should_stop_recording'):
                    self.recorder.should_stop_recording = True
                if hasattr(self.recorder, 'is_recording'):
                    self.recorder.is_recording = False
                
                # Method 2: Stop recording thread
                if hasattr(self.recorder, 'recording_thread') and self.recorder.recording_thread:
                    try:
                        self.recorder.recording_thread.join(timeout=1)
                    except:
                        pass
                
                # Method 3: Try normal stop first
                try:
                    self.recorder.stop_recording()
                    self.log_message("🛑 Normal stop successful")
                except Exception as e:
                    self.log_message(f"⚠️ Normal stop failed: {e}")
            
            # Force stop camera worker if it's stuck in error loop
            if hasattr(self, 'camera_worker') and self.camera_worker:
                self.log_message("🔧 Force stopping camera worker...")
                self.camera_worker.error_count = 0  # Reset error counter
                self.camera_worker.running = False  # Force stop
                
                # Multiple attempts to stop the thread
                if self.camera_worker.isRunning():
                    # Method 1: Normal quit
                    self.camera_worker.quit()
                    if not self.camera_worker.wait(1000):  # Wait 1 second
                        # Method 2: Force terminate
                        self.log_message("⚠️ Normal stop failed - force terminating...")
                        self.camera_worker.terminate()
                        if not self.camera_worker.wait(1000):  # Wait another second
                            # Method 3: Mark as stopped (last resort)
                            self.log_message("⚠️ Thread termination timeout - marking as stopped")
                        else:
                            self.log_message("✅ Camera worker terminated successfully")
                    else:
                        self.log_message("✅ Camera worker stopped normally")
                else:
                    self.log_message("✅ Camera worker already stopped")
            
            # Force update UI state immediately
            self.recording_active = False
            self.recording_status.setText("Recording: ⚠️ EMERGENCY STOPPED")
            self.record_button.setText("🔴 Start Recording") 
            self.record_button.setStyleSheet("QPushButton { background-color: #e74c3c; }")
            self.emergency_stop_button.setEnabled(False)
            self.recording_time.setText("Duration: 00:00")
            
            # Try to save what was recorded
            try:
                if hasattr(self.recorder, 'save_raw_data'):
                    self.recorder.save_raw_data()
                if hasattr(self.recorder, 'save_metadata'):
                    self.recorder.save_metadata()
                self.log_message("💾 Partial recording data saved")
            except Exception as save_error:
                self.log_message(f"⚠️ Could not save partial recording: {save_error}")
            
            # Force reset UI state
            self.reset_recording_ui()
            
            self.log_message("✅ Emergency stop completed - Recording terminated")
            
        except Exception as e:
            self.log_message(f"❌ Emergency stop error: {e}")
    
    def on_camera_error(self, error):
        """Handle camera errors."""
        self.log_message(f"❌ Camera error: {error}")
    
    def closeEvent(self, event):
        """Handle window close."""
        try:
            self.log_message("🛑 Shutting down...")
            
            if self.recording_active:
                self.stop_recording()
            
            if self.playback_active:
                self.stop_playback()
            
            self.stop_camera_worker()
            
            if self.recorder and hasattr(self.recorder, 'cleanup'):
                self.recorder.cleanup()
            
            self.recording_timer.stop()
            self.playback_timer.stop()
            event.accept()
            
        except Exception as e:
            self.log_message(f"❌ Shutdown error: {e}")
            event.accept()


def main():
    """Main application entry point."""
    print("🚀 Starting Qt-based RealSense D405 GUI...")
    
    app = QApplication(sys.argv)
    app.setApplicationName("RealSense D405 Recorder")
    
    try:
        window = RealSenseGUI()
        window.show()
        sys.exit(app.exec())
        
    except Exception as e:
        print(f"❌ Failed to start Qt GUI: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()