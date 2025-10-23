#!/bin/bash

# RealSense D405 3D Video Recorder - Simplified Launcher
# High-performance CUDA-accelerated 3D recording system

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

print_header() {
    echo -e "${CYAN}🎥 RealSense D405 3D Video Recorder${NC}"
    echo -e "${CYAN}=================================${NC}"
    echo -e "${BLUE}CUDA-Accelerated 3D Recording System${NC}"
    echo ""
}

check_environment() {
    # Check virtual environment
    if [[ ! -d ".venv" ]]; then
        echo -e "${YELLOW}📦 Setting up Python environment...${NC}"
        python3 -m venv .venv
        source .venv/bin/activate
        pip install --upgrade pip
        pip install -r requirements.txt
        echo -e "${GREEN}✅ Environment setup complete${NC}"
    else
        source .venv/bin/activate
    fi

    # Check CUDA availability
    if python -c "import cupy; cupy.cuda.is_available()" 2>/dev/null; then
        CUDA_STATUS="${GREEN}🚀 CUDA Available${NC}"
    else
        CUDA_STATUS="${YELLOW}⚠️ CPU Only${NC}"
    fi
}

launch_recorder() {
    print_header
    check_environment
    
    echo -e "$CUDA_STATUS"
    echo ""
    echo -e "${GREEN}🚀 Starting RealSense D405 30fps Recorder (Default)...${NC}"
    echo ""
    
    # Launch the optimized 30fps recorder by default
    python -m realsense_recorder.gui_main
}

show_help() {
    cat << 'EOF'
🎬 RealSense D405 3D Recorder - Launch Options

USAGE:
    ./start.sh [option]

OPTIONS:
    (no option)     Start the optimized 30fps GUI recorder (default)
    --test, -t      Run camera connection and capability tests  
    --cli, -c       Start command-line recorder (no GUI)
    --help, -h      Show this help message
    --test-30fps    Test 30fps recording performance
    --test-optimized Test ultra-optimized 30fps performance
FEATURES:
    • 30fps RGBD recording with real-time preview
    • CUDA GPU acceleration for faster processing
    • Asynchronous recording stop (3-5 seconds vs 50+ seconds)
    • Real-time color and depth preview with FPS monitoring
    • Automatic NPZ file compression
    • Emergency stop hotkey (Ctrl+Alt+S)

REQUIREMENTS:  
    • Intel RealSense D405 camera
    • Python 3.x with required packages (see requirements.txt)
    • CUDA-capable GPU (recommended for best performance)

EXAMPLES:
    ./start.sh              # Launch 30fps GUI recorder (default)
    ./start.sh --test       # Test camera connection
    ./start.sh --cli        # Use command-line interface
    ./start.sh --test-optimized # Test max performance
For detailed setup: see README.md
EOF
}

# Handle command line arguments
    case "$1" in
        --test|-t|test)
            echo "🧪 Running Camera Tests..."
            python3 quick_test.py
            ;;
        --cli|-c|cli)  
            echo "🖥️ Starting CLI Recorder..."
            python -m realsense_recorder.cli_main
            ;;
        --help|-h|help)
            show_help
            ;;
        --test-30fps)
            echo "🎯 Testing 30fps Performance..."
            python3 test_30fps.py
            ;;
        --test-optimized)
            echo "🚀 Testing Optimized 30fps Performance..."
            python3 test_optimized_30fps.py
            ;;
        *)
            launch_recorder
            ;;
    esac