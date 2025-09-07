import tkinter as tk
from tkinter import ttk
from gui.components import TextWidgetComponent


class RawOutputSection:
    
    def __init__(self, parent_notebook, app_instance):
        self.parent_notebook = parent_notebook
        self.app = app_instance
        
        self.main_frame = ttk.Frame(self.parent_notebook)
        self.parent_notebook.add(self.main_frame, text="📋 Raw Output")
        
        self.raw_text_component = None
        
        self.setup_ui()
    
    def setup_ui(self):
        raw_container = ttk.Frame(self.main_frame)
        raw_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        title_frame = ttk.Frame(raw_container)
        title_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(title_frame, text="Raw Command Output - Filesystem & System Updates", 
                 font=("Arial", 12, "bold")).pack(side=tk.LEFT)
        
        ttk.Label(title_frame, text="Combined output from all Ansible commands", 
                 font=("Arial", 9), foreground="gray").pack(side=tk.RIGHT)
        
        text_frame = ttk.Frame(raw_container)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        self.raw_text_component = TextWidgetComponent(text_frame, wrap=tk.NONE, font=("Courier", 10))
        self.app.raw_text = self.raw_text_component.setup_ui()
    
    def update_raw_output(self, data):
        self.raw_text_component.clear()
        
        raw_content = "=== FILESYSTEM DATA ===\n"
        raw_content += data.get('raw_output', 'No filesystem data available')
        raw_content += "\n\n=== SYSTEM UPDATES DATA ===\n"
        raw_content += data.get('updates_raw_output', 'No updates data available')
        raw_content += "\n\n=== TOP PROCESSES DATA ===\n"
        raw_content += data.get('processes_raw_output', 'No top processes data available')
        
        self.raw_text_component.insert_text(raw_content, "1.0")
