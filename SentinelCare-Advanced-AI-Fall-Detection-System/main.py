"""
Main Entry Point

This is the main entry point for the Smart Elderly Care System.
It can be used to start the backend server or camera nodes.
"""

import argparse
import sys
from backend.server import run_server
from camera_nodes.camera_node import CameraNode
from config import config


def start_backend():
    """Start the backend server."""
    print("=" * 50)
    print("Smart Elderly Care System - Backend Server")
    print("=" * 50)
    run_server(
        host=config.SERVER_HOST,
        port=config.SERVER_PORT,
        debug=config.DEBUG
    )


def start_camera_node(node_id: str, camera_id: int = 0):
    """Start a camera node."""
    print("=" * 50)
    print(f"Smart Elderly Care System - Camera Node: {node_id}")
    print("=" * 50)
    
    camera = CameraNode(camera_id=camera_id, node_id=node_id)
    camera.start_streaming()
    
    # Keep running until interrupted
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down camera node...")
        camera.stop_streaming()


def main():
    """Main entry point with command-line argument parsing."""
    parser = argparse.ArgumentParser(
        description="Smart Elderly Care System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start backend server
  python main.py --mode backend
  
  # Start camera node
  python main.py --mode camera --node-id camera_01 --camera-id 0
        """
    )
    
    parser.add_argument(
        '--mode',
        choices=['backend', 'camera'],
        required=True,
        help='Mode to run: backend server or camera node'
    )
    
    parser.add_argument(
        '--node-id',
        type=str,
        help='Camera node ID (required for camera mode)'
    )
    
    parser.add_argument(
        '--camera-id',
        type=int,
        default=0,
        help='Camera device ID (default: 0)'
    )
    
    args = parser.parse_args()
    
    if args.mode == 'backend':
        start_backend()
    elif args.mode == 'camera':
        if not args.node_id:
            print("Error: --node-id is required for camera mode")
            sys.exit(1)
        start_camera_node(args.node_id, args.camera_id)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
