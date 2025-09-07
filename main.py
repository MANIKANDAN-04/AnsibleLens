#!/usr/bin/env python3

import tkinter as tk
from tkinter import messagebox
import sys
import os
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.application import AnsibleSystemMonitor


def main():
    parser = argparse.ArgumentParser(description='Ansible Lens - System Monitor')
    parser.add_argument('--web', action='store_true', help='Start web interface at localhost:2424 (same UI as desktop)')
    parser.add_argument('--desktop', action='store_true', help='Start desktop GUI interface (default)')
    parser.add_argument('--host', default='localhost', help='Web interface host (default: localhost)')
    parser.add_argument('--port', type=int, default=2424, help='Web interface port (default: 2424)')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode for web interface')
    
    args = parser.parse_args()
    
    
    if not args.web and not args.desktop:
        args.desktop = True
    
    if args.web:
        
        try:
            from web_interface import start_enhanced_web
            start_enhanced_web(host=args.host, port=args.port)
        except ImportError as e:
            print(f"Error: Web interface module not found: {e}")
            sys.exit(1)
        except Exception as e:
            print(f"Error starting web interface: {e}")
            sys.exit(1)
    else:
        
        try:
            root = tk.Tk()
            app = AnsibleSystemMonitor(root)
            root.mainloop()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start the application: {str(e)}")
            print(f"Error starting application: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()
