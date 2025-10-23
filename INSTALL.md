# 📦 Installation Guide

## RealSense D405 3D Video Recorder v1.0.0

### 🚀 Quick Installation

**Option 1: Install from Wheel (Recommended)**
```bash
pip install dist/realsense_d405_recorder-1.0.0-py3-none-any.whl
```

**Option 2: Install from Source**
```bash
pip install dist/realsense-d405-recorder-1.0.0.tar.gz
```

**Option 3: Development Installation**
```bash
git clone <repository>
cd realsense-d405-recorder
pip install -e .
```

### 📋 Prerequisites

1. **Intel RealSense D405 Camera**
2. **Python 3.8+**
3. **Intel RealSense SDK 2.0**
   ```bash
   # Ubuntu/Debian
   sudo apt-key adv --keyserver keys.gnupg.net --recv-key F6E65AC044F831AC80A06380C8B3A55A6F3EFCDE
   sudo add-apt-repository "deb https://librealsense.jfrog.io/artifactory/debian/ubuntu focal main"
   sudo apt update
   sudo apt install librealsense2-devel librealsense2-utils
   ```

### 🎮 Usage

**GUI Application (30fps RGBD Recorder)**
```bash
realsense-recorder
```

**Command Line Interface**
```bash
realsense-cli
```

**Development Commands**
```bash
# Test camera
python quick_test.py

# Test 30fps performance
python test_optimized_30fps.py

# Legacy launcher
./start.sh
```

### 🔧 Optional: CUDA Acceleration

For maximum performance with CUDA acceleration:
```bash
pip install "realsense-d405-recorder[cuda]"
```

### 📁 Package Contents

```
realsense_d405_recorder-1.0.0/
├── realsense_recorder/           # Main package
│   ├── core.py                   # Recording engine
│   ├── gui_main.py               # 30fps GUI entry point
│   ├── gui_30fps.py              # 30fps optimized GUI
│   ├── gui_base.py               # Base GUI framework
│   ├── cli_main.py               # CLI entry point
│   ├── cli.py                    # CLI interface
│   ├── cuda_utils.py             # CUDA acceleration
│   └── config_d405_30fps_simple.json  # Default config
├── setup.py                      # Installation script
├── requirements.txt              # Dependencies
├── LICENSE                       # MIT License
└── README.md                     # Documentation
```

### 🎯 Key Features

- **True 30fps RGBD recording**
- **CUDA GPU acceleration**
- **Real-time color + depth preview**
- **Multiple output formats** (MP4, NPZ, PLY)
- **Emergency stop functionality**
- **Console commands for easy access**
- **Cross-platform support**

### 🛠️ Commands Reference

| Command | Description |
|---------|-------------|
| `realsense-recorder` | Launch 30fps GUI recorder |
| `realsense-cli` | Launch command-line interface |
| `python -m realsense_recorder.gui_main` | Alternative GUI launch |
| `python -m realsense_recorder.cli_main` | Alternative CLI launch |

### 📊 Performance

- **Camera Capture**: True 30fps (tested)
- **Processing**: 100% frame capture (no drops)
- **File Formats**: Optimized H.264/MP4 + NPZ compression
- **Hardware**: Supports CUDA acceleration (15.3GB GPU tested)

### 🔍 Troubleshooting

**Import Error**: Ensure Intel RealSense SDK is installed
**CUDA Issues**: Install CuPy with `pip install cupy`
**Camera Not Found**: Check USB 3.0+ connection and permissions

### 📄 License

MIT License - Free for personal and commercial use.

---

**Enjoy your high-performance 30fps 3D video recording! 🎬🚀**