"""
RealSense D405 3D Video Recorder
High-performance 30fps RGBD recording system with CUDA acceleration.
"""

__version__ = "1.0.0"
__author__ = "AI Assistant"
__license__ = "MIT"

from .core import RealSense3DRecorder
from .gui_30fps import RealSense30fpsGUI

__all__ = [
    'RealSense3DRecorder',
    'RealSense30fpsGUI'
]