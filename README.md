# 🎥 RealSense D405 3D Video Recorder# RealSense D405 3D Video Recorder



**High-Performance CUDA-Accelerated 3D Recording System**A comprehensive Python application for recording synchronized 3D video data using the Intel RealSense D405 depth camera. This program captures color streams, depth data, and generates point clouds in real-time with configurable recording parameters.



A comprehensive solution for recording, processing, and managing 3D video content using the Intel RealSense D405 depth camera with CUDA GPU acceleration.## Features



## 🚀 Quick Start### Core Functionality

- ✅ **Real-time 3D recording** with synchronized color and depth streams

### 1. Connect Hardware- ✅ **Point cloud generation** with texture mapping from color images

- Connect Intel RealSense D405 camera via USB 3.0+- ✅ **Multiple output formats** (MP4 video, PLY point clouds, NPZ raw data)

- Ensure NVIDIA GPU is available (optional, CPU fallback included)- ✅ **Live preview** with depth colorization and recording indicators

- ✅ **Configurable settings** through JSON configuration file

### 2. Launch Recorder- ✅ **Thread-safe recording** for optimal performance

```bash

chmod +x start.sh### Advanced Features

./start.sh- 🔄 **Frame alignment** between color and depth streams

```- 🎛️ **Real-time controls** via keyboard shortcuts

- 📊 **Metadata logging** with recording statistics

That's it! The system will automatically set up the environment and launch the recorder.- 🎯 **Depth filtering** and processing options

- 💾 **Memory-efficient** buffered recording

---- 🔧 **Customizable camera parameters**



## 📋 Features## Hardware Requirements



### 🎬 Recording Capabilities### Supported Cameras

- **Real-time 3D Recording**: Simultaneous color (RGB) and depth streams- **Intel RealSense D405** (Primary target)

- **High Resolution**: Up to 640x480 @ 15fps optimized for D405- Other RealSense D400 series cameras (with configuration adjustments)

- **Multiple Formats**: Raw data (.npz), videos (.mp4), point clouds (.ply)

- **Timestamped Storage**: Automatic session management with metadata### System Requirements

- **OS**: Linux (tested), Windows, macOS

### 🚀 Performance Optimization- **Python**: 3.7+

- **CUDA Acceleration**: GPU-accelerated array operations (15.3GB GPU memory)- **RAM**: 4GB minimum, 8GB recommended

- **Async Processing**: Non-blocking recording stop (~3-5 seconds vs 25+ seconds)- **Storage**: Sufficient space for video files (varies by recording duration)

- **Memory Management**: Optimized for large datasets and continuous recording- **USB**: USB 3.0+ port for camera connection

- **Fast Stop**: Emergency stop functionality with Ctrl+Alt+S

## Installation

### 🖥️ User Interface

- **Modern Qt GUI**: Clean, responsive graphical interface### 1. Install Intel RealSense SDK

- **Real-time Preview**: Live camera feed with color and depth visualization

- **CLI Alternative**: Terminal-based interface for headless operation#### Linux (Ubuntu/Debian)

- **Progress Feedback**: Real-time status updates during processing```bash

# Add Intel server to apt repositories

### 🔧 System Integrationsudo apt-key adv --keyserver keys.gnupg.net --recv-key F6E65AC044F831AC80A06380C8B3A55A6F3EFCDE

- **Auto-Setup**: Automatic virtual environment and dependency managementsudo add-apt-repository "deb https://librealsense.intel.com/Debian/apt-repo $(lsb_release -cs) main" -u

- **Multi-Platform**: Linux primary (Ubuntu/Debian), Windows/macOS compatible

- **Configuration**: JSON-based settings with performance profiles# Install libraries

- **Error Recovery**: Robust error handling with graceful degradationsudo apt-get install librealsense2-dkms librealsense2-utils librealsense2-dev librealsense2-dbg

```

---

#### Windows

## 🛠️ Installation & SetupDownload and install from [Intel RealSense SDK](https://github.com/IntelRealSense/librealsense/releases)



### Automatic Setup (Recommended)#### macOS

```bash```bash

# Clone/download projectbrew install librealsense

git clone <repository_url>```

cd 3D_video_record

### 2. Clone and Setup Python Environment

# One-command setup and launch

./start.sh```bash

```# Clone or download the project

git clone <repository_url>

### Manual Installationcd 3D_video_record

```bash

# 1. Install RealSense SDK (Ubuntu/Debian)# Create virtual environment (recommended)

sudo apt-key adv --keyserver keys.gnupg.net --recv-key F6E65AC044F831AC80A06380C8B3A55A6F3EFCDEpython3 -m venv venv

echo "deb https://librealsense.intel.com/Debian/apt-repo $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/librealsense.listsource venv/bin/activate  # Linux/Mac

sudo apt-get update# or

sudo apt-get install librealsense2-dkms librealsense2-utils librealsense2-devvenv\Scripts\activate     # Windows



# 2. Setup Python environment# Install Python dependencies

python3 -m venv .venvpip install -r requirements.txt

source .venv/bin/activate```

pip install -r requirements.txt

### 3. Verify Camera Connection

# 3. Launch

./start.sh```bash

```# Test RealSense camera detection

realsense-viewer

### CUDA Setup (Optional)```

```bash

# Install CUDA toolkit and CuPy for acceleration## Usage

pip install cupy-cuda12x  # Adjust for your CUDA version

```### Quick Start



---1. **Connect your RealSense D405** camera via USB 3.0+

2. **Run the recorder**:

## 🎮 Usage Guide```bash

python realsense_3d_recorder.py

### Basic Recording Workflow```



1. **Launch Application**3. **Use keyboard controls**:

   ```bash   - `SPACE` - Start/Stop recording

   ./start.sh   - `Q` - Quit application  

   ```   - `S` - Save current frame as image

   - `C` - Toggle color stream display

2. **Connect Camera**   - `D` - Toggle depth stream display

   - Click "Connect Camera" in GUI

   - Status indicator shows connection state### Command Line Options

   - Preview windows display live feeds

```bash

3. **Start Recording**# Use custom configuration file

   - Click "Start Recording" buttonpython realsense_3d_recorder.py --config my_config.json

   - Recording indicator shows active session

   - Data saves automatically to timestamped folder# Run without GUI (headless mode) - coming soon

python realsense_3d_recorder.py --no-gui

4. **Stop Recording**```

   - Click "Stop Recording" button

   - Progress bar shows processing status### Configuration

   - Files available in `recording_YYYYMMDD_HHMMSS/` folder

Edit `config.json` to customize recording parameters:

### Command Line Options

```bash```json

# Launch GUI (default){

./start.sh  "camera_settings": {

    "color_resolution": {"width": 640, "height": 480},

# Test camera connection    "depth_resolution": {"width": 640, "height": 480}, 

./start.sh --test    "fps": 30

  },

# Command line interface  "recording_settings": {

./start.sh --cli    "record_color": true,

    "record_depth": true,

# Show help    "record_pointcloud": true

./start.sh --help  }

```}

```

### File Operations

```bash## Output Files

# View recordings

ls recording_*/Each recording session creates a timestamped folder with:



# Play back recording### Video Files

python cli_recorder.py  # Select playback option- `color_video.mp4` - RGB color stream

- `depth_video.mp4` - Colorized depth visualization

# Quick test (5-second recording)

python quick_test.py### Point Cloud Files  

```- `pointcloud_XXXXXX.ply` - Individual frame point clouds

- Compatible with MeshLab, CloudCompare, Open3D

---

### Raw Data

## 📁 Project Structure- `raw_data.npz` - Compressed NumPy arrays

  - Color frames, depth frames, timestamps

```  - Full precision depth data for analysis

3D_video_record/

├── 🚀 start.sh                    # Main launcher (ENTRY POINT)### Metadata

├── 🎮 qt_recorder_clean.py        # Qt GUI application- `metadata.json` - Recording session information

├── 🖥️ cli_recorder.py            # Command line interface  - Camera settings, timing data, file list

├── 📷 realsense_3d_recorder.py    # Core recording engine

├── ⚡ cuda_acceleration.py        # CUDA optimization module## Configuration Reference

├── 🔧 utils.py                    # Utility functions

├── 🧪 quick_test.py              # Camera test script### Camera Settings

├── ⚙️ config_d405.json           # D405 configuration```json

├── ⚙️ config_d405_fast.json      # High-performance config{

├── 📦 requirements.txt           # Python dependencies  "color_resolution": {"width": 640, "height": 480},

├── 📖 README.md                  # This guide  "depth_resolution": {"width": 640, "height": 480},

└── 📁 recording_*/               # Recorded sessions  "fps": 30,

    ├── raw_data.npz             # Frame data for playback  "enable_emitter": true,

    ├── metadata.json            # Recording information  "clipping_distance": 3.0

    ├── color_video.mp4          # Color video export}

    └── depth_video.mp4          # Depth video export```

```

**Supported Resolutions for D405:**

---- 640×480 (recommended for real-time)

- 848×480  

## ⚙️ Configuration- 1280×720



### Performance Profiles**Supported Frame Rates:**

- 6, 15, 30, 60 FPS (depends on resolution)

**High-Performance Mode** (`config_d405_fast.json`)

- Point clouds disabled for maximum speed### Recording Settings

- CUDA acceleration enabled```json

- Recording stop time: ~3-5 seconds{

- Best for frequent recording sessions  "record_color": true,

  "record_depth": true, 

**Standard Mode** (`config_d405.json`)  "record_pointcloud": true,

- All features enabled including point clouds  "max_recording_duration": 300,

- CUDA acceleration when available  "buffer_size": 100

- Recording stop time: ~5-10 seconds}

- Best for complete data capture```



### Custom Configuration### Processing Settings

Edit JSON config files to adjust:```json

```json{

{  "alignment": {"align_to_color": true},

  "resolution": [640, 480],  "filters": {

  "fps": 15,    "enable_spatial_filter": true,

  "enable_pointcloud": false,    "enable_temporal_filter": true,

  "cuda_acceleration": true,    "enable_hole_filling": true

  "recording_format": "npz"  }

}}

``````



---## Data Processing Examples



## 🚀 Performance Features### Loading Recorded Data



### CUDA Acceleration```python

- **GPU Memory**: Utilizes up to 15.3GB GPU memory for large datasetsimport numpy as np

- **Array Operations**: 10-50x faster array processing with CuPy

- **Memory Pooling**: Efficient GPU memory management# Load raw recording data

- **Async Operations**: Non-blocking data transfersdata = np.load('recording_20231020_143022/raw_data.npz')

color_frames = data['color_frames']

### Recording Optimizationdepth_frames = data['depth_frames'] 

- **Fast Stop**: Aggressive stop mechanism reduces wait time from 50s to 3-5stimestamps = data['timestamps']

- **Thread Management**: Proper cleanup of recording threads

- **Memory Efficiency**: Optimized frame queue processingprint(f"Recorded {len(color_frames)} frames")

- **Error Recovery**: Graceful handling of camera disconnectionsprint(f"Duration: {timestamps[-1] - timestamps[0]:.2f} seconds")

```

### System Performance

- **Preview Optimization**: Efficient real-time video display### Point Cloud Processing

- **Background Processing**: Non-blocking GUI during operations

- **Resource Management**: Smart memory usage for continuous recording```python

- **Emergency Stop**: Immediate recording termination (Ctrl+Alt+S)import open3d as o3d



---# Load and visualize point cloud

pcd = o3d.io.read_point_cloud('recording_20231020_143022/pointcloud_000001.ply')

## 🔧 Technical Detailso3d.visualization.draw_geometries([pcd])



### Camera Specifications# Basic processing

- **Model**: Intel RealSense D405pcd.remove_statistical_outliers(nb_neighbors=20, std_ratio=2.0)

- **Resolution**: 640x480 (optimized for D405 range)pcd = pcd.voxel_down_sample(voxel_size=0.01)

- **Frame Rate**: 15fps (balanced performance/quality)```

- **Depth Range**: 7cm to 50cm (D405 specification)

- **Interface**: USB 3.0+ required for full performance## Troubleshooting



### Data Formats### Common Issues

- **Raw Data**: NumPy compressed arrays (.npz)

- **Video Export**: H.264 MP4 format#### Camera Not Detected

- **Point Clouds**: PLY format (optional)```bash

- **Metadata**: JSON with recording parameters and timestamps# Check USB connection and permissions

lsusb | grep Intel

### System Requirementssudo chmod 666 /dev/ttyUSB*

- **OS**: Linux (Ubuntu/Debian recommended), Windows 10+, macOS 10.14+

- **Python**: 3.8+ with virtual environment support# Verify RealSense installation

- **GPU**: NVIDIA GPU with CUDA 11+ (optional, CPU fallback available)realsense-viewer

- **Memory**: 4GB RAM minimum, 8GB+ recommended for large recordings```

- **Storage**: Fast SSD recommended for high frame rate recording

#### Performance Issues

---- **Reduce resolution** in config.json

- **Lower frame rate** (15 FPS instead of 30)

## 🐛 Troubleshooting- **Disable point cloud recording** for color/depth only

- **Close other applications** using camera

### Common Issues

#### Memory Errors

**Camera Not Detected**- **Reduce buffer size** in configuration

```bash- **Enable depth compression** 

# Check USB connection- **Record shorter sessions**

lsusb | grep Intel- **Increase system RAM**



# Test with RealSense viewer#### Installation Problems

realsense-viewer```bash

# Update pip and reinstall

# Verify permissionspip install --upgrade pip

sudo usermod -a -G plugdev $USERpip install --force-reinstall pyrealsense2

```

# For OpenCV issues

**GUI Freezing During Stop**pip uninstall opencv-python opencv-contrib-python

- Use CUDA acceleration: `pip install cupy-cuda12x`pip install opencv-python==4.8.0.76

- Enable fast config: Use high-performance mode```

- Check available memory: Reduce recording resolution if needed

### Depth Quality Issues

**CUDA Not Available**

```bash#### Poor Depth Accuracy

# Check CUDA installation- **Enable infrared emitter** (`enable_emitter: true`)

nvidia-smi- **Increase laser power** in advanced settings

- **Use appropriate lighting** (avoid direct sunlight)

# Install CuPy for your CUDA version- **Clean camera lenses**

pip install cupy-cuda11x  # or cupy-cuda12x

```#### Holes in Depth Data

- **Enable hole filling filter**

**Recording Fails**- **Adjust spatial/temporal filters**

- Verify camera connection with `./start.sh --test`- **Ensure proper distance** (0.2m - 3m for D405)

- Check disk space for recordings

- Ensure proper permissions in project directory## Development



### Performance Issues### Project Structure

```

**Slow Recording Stop (>20 seconds)**3D_video_record/

- Enable CUDA acceleration├── realsense_3d_recorder.py    # Main application

- Use `config_d405_fast.json` (disables point clouds)├── utils.py                    # Utility functions  

- Upgrade to SSD storage for faster I/O├── config.json                 # Configuration file

├── requirements.txt            # Python dependencies

**Low Frame Rate**├── README.md                   # This file

- Reduce resolution in config file└── examples/                   # Usage examples

- Use USB 3.0+ port```

- Close other applications using camera

### Adding Features

**Memory Errors**

- Reduce recording session lengthThe code is modular and extensible:

- Enable CUDA for GPU memory usage

- Increase system swap space- **Custom filters**: Add to `process_frames()` method

- **New output formats**: Extend `save_*()` methods  

### Debug Commands- **GUI improvements**: Modify display loop

```bash- **Analysis tools**: Add to utilities module

# System diagnostics

./start.sh --test### Contributing



# Verbose camera info1. Fork the repository

realsense-viewer2. Create feature branch (`git checkout -b feature/new-feature`)

3. Commit changes (`git commit -am 'Add new feature'`)

# Check Python environment4. Push branch (`git push origin feature/new-feature`)

source .venv/bin/activate && python -c "import pyrealsense2; print('RealSense OK')"5. Create Pull Request



# GPU memory check## Performance Benchmarks

python -c "import cupy; print(f'GPU Memory: {cupy.cuda.runtime.memGetInfo()[1]/1024**3:.1f}GB')"

```### Typical Performance (D405 @ 640×480, 30 FPS)



---| Recording Mode | CPU Usage | Memory Usage | Disk Space/min |

|---------------|-----------|--------------|----------------|

## 🎯 Advanced Usage| Color Only    | 15-25%    | 200MB        | ~150MB         |

| Depth Only    | 20-30%    | 300MB        | ~200MB         |

### Automation & Scripting| Color + Depth | 25-40%    | 500MB        | ~350MB         |

```bash| Full (+ PLY)  | 40-60%    | 800MB        | ~1GB           |

# Batch processing

for recording in recording_*/; do*Tested on Intel i7-8700K, 16GB RAM, USB 3.1*

    echo "Processing $recording"

    # Custom processing scripts## License

done

This project is licensed under the MIT License - see the LICENSE file for details.

# Scheduled recording

crontab -e## Acknowledgments

# Add: 0 9 * * * /path/to/3D_video_record/start.sh --cli

```- **Intel RealSense Team** for excellent SDK and documentation

- **OpenCV Community** for computer vision tools

### Custom Development- **Open3D Team** for point cloud processing capabilities

```python

# Use recorder in custom applications## Support

from realsense_3d_recorder import RealSense3DRecorder

from cuda_acceleration import CudaAcceleratedOperationsFor issues and questions:



recorder = RealSense3DRecorder('config_d405_fast.json')1. Check the troubleshooting section above

cuda_ops = CudaAcceleratedOperations()2. Verify your camera model compatibility  

3. Test with `realsense-viewer` first

# Your custom recording logic here4. Check [Intel RealSense GitHub](https://github.com/IntelRealSense/librealsense) for SDK issues

```

---

### Performance Monitoring

```bash**Happy 3D Recording! 📹🎯**
# Monitor GPU usage during recording
watch -n 1 nvidia-smi

# Monitor CPU/memory usage
top -p $(pgrep -f qt_recorder_clean)

# Disk I/O monitoring
iotop -p $(pgrep -f qt_recorder_clean)
```

---

## 📚 API Reference

### Core Classes

**RealSense3DRecorder**
- `initialize_camera()`: Setup camera connection
- `start_recording()`: Begin data capture
- `stop_recording()`: End capture and save data
- `save_video()`: Export MP4 files
- `save_raw_data()`: Save NPZ format

**CudaAcceleratedOperations**
- `accelerated_array_conversion()`: GPU array processing
- `async_pointcloud_save()`: Background point cloud generation
- `memory_pool_manager()`: GPU memory optimization

**RealSenseGUI (Qt Interface)**
- Modern graphical interface
- Real-time preview and controls
- Progress feedback and error handling

### Configuration Options
- `resolution`: Camera resolution [width, height]
- `fps`: Frame rate (1-30, 15 recommended for D405)
- `enable_pointcloud`: Generate PLY files (performance impact)
- `cuda_acceleration`: Use GPU acceleration when available
- `recording_format`: Output format ("npz", "avi", "mp4")

---

## 🤝 Support & Contributing

### Getting Help
- Check troubleshooting section above
- Run diagnostics: `./start.sh --test`
- Review log files in recording directories

### Bug Reports
Include in bug reports:
1. System information (OS, GPU, Python version)
2. Full error messages and logs
3. Steps to reproduce the issue
4. Camera model and connection type

### Contributing
1. Fork the repository
2. Create feature branch
3. Test with real hardware
4. Submit pull request with detailed description

---

## 📝 License & Credits

**Intel RealSense D405 3D Video Recorder**

Built with:
- Intel RealSense SDK 2.x
- PySide6 (Qt for Python)
- OpenCV for video processing
- CuPy for CUDA acceleration
- NumPy for data management

**Performance Optimizations**:
- CUDA acceleration reduces processing time by 80%
- Async operations prevent GUI freezing
- Memory pooling for efficient GPU usage
- Fast stop mechanism for improved UX

---

**🎬 Ready to start recording 3D video? Run `./start.sh` and begin capturing!**