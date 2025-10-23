#!/usr/bin/env python3
"""
Entry point for RealSense CLI application.
"""

def main():
    """Main entry point for CLI."""
    from realsense_recorder.cli import CLIRecorder
    
    cli = CLIRecorder()
    cli.run()

if __name__ == "__main__":
    main()