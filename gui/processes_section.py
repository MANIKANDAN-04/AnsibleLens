
import tkinter as tk
from tkinter import ttk
from gui.components import TreeViewComponent, ThresholdSettings, SummaryLabels, ControlsFrame


class ProcessesSection:
    
    def __init__(self, parent_notebook, app_instance):
        self.parent_notebook = parent_notebook
        self.app = app_instance
        
        self.main_frame = ttk.Frame(self.parent_notebook)
        self.parent_notebook.add(self.main_frame, text="⚡ Top Processes")
        
        self.cpu_processes_tree = None
        self.memory_processes_tree = None
        self.processes_notebook = None
        
        self.setup_ui()
    
    def setup_ui(self):
        processes_container = ttk.Frame(self.main_frame)
        processes_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.create_threshold_controls(processes_container)
        
        self.create_title_and_controls(processes_container)
        
        self.create_summary_frame(processes_container)
        
        separator = ttk.Separator(processes_container, orient='horizontal')
        separator.pack(fill=tk.X, pady=(0, 10))
        
        self.create_processes_notebook(processes_container)
    
    def create_threshold_controls(self, parent):
        controls_frame = ttk.Frame(parent)
        controls_frame.pack(fill=tk.X, pady=(0, 10))
        
        threshold_frame = ttk.LabelFrame(controls_frame, text="Process Threshold Settings", padding="5")
        threshold_frame.pack(side=tk.LEFT)
        
        ttk.Label(threshold_frame, text="CPU High ≥").grid(row=0, column=0, padx=(0, 5))
        cpu_high_spinbox = ttk.Spinbox(threshold_frame, from_=1, to=100, width=5, 
                                      textvariable=self.app.cpu_high_threshold,
                                      command=self.app.on_process_threshold_change)
        cpu_high_spinbox.grid(row=0, column=1)
        ttk.Label(threshold_frame, text="%").grid(row=0, column=2, padx=(0, 10))
        
        ttk.Label(threshold_frame, text="CPU Med ≥").grid(row=0, column=3, padx=(0, 5))
        cpu_med_spinbox = ttk.Spinbox(threshold_frame, from_=1, to=100, width=5, 
                                     textvariable=self.app.cpu_medium_threshold,
                                     command=self.app.on_process_threshold_change)
        cpu_med_spinbox.grid(row=0, column=4)
        ttk.Label(threshold_frame, text="%").grid(row=0, column=5, padx=(0, 15))
        
        ttk.Label(threshold_frame, text="Mem High ≥").grid(row=0, column=6, padx=(0, 5))
        mem_high_spinbox = ttk.Spinbox(threshold_frame, from_=1, to=100, width=5, 
                                      textvariable=self.app.memory_high_threshold,
                                      command=self.app.on_process_threshold_change)
        mem_high_spinbox.grid(row=0, column=7)
        ttk.Label(threshold_frame, text="%").grid(row=0, column=8, padx=(0, 10))
        
        ttk.Label(threshold_frame, text="Mem Med ≥").grid(row=0, column=9, padx=(0, 5))
        mem_med_spinbox = ttk.Spinbox(threshold_frame, from_=1, to=100, width=5, 
                                     textvariable=self.app.memory_medium_threshold,
                                     command=self.app.on_process_threshold_change)
        mem_med_spinbox.grid(row=0, column=10)
        ttk.Label(threshold_frame, text="%").grid(row=0, column=11, padx=(0, 10))
        
        apply_process_btn = ttk.Button(threshold_frame, text="Apply", command=self.app.apply_process_thresholds)
        apply_process_btn.grid(row=0, column=12, padx=(10, 0))
    
    def create_title_and_controls(self, parent):
        title_frame = ttk.Frame(parent)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(title_frame, text="Top 20 Processes by CPU and Memory Usage", 
                 font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        
        host_frame = ttk.Frame(title_frame)
        host_frame.pack(side=tk.RIGHT)
        
        ttk.Label(host_frame, text="Select Host:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.app.processes_host_var = tk.StringVar()
        self.app.processes_host_combo = ttk.Combobox(host_frame, textvariable=self.app.processes_host_var, 
                                                    state="readonly", width=20)
        self.app.processes_host_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.app.processes_host_combo.bind("<<ComboboxSelected>>", self.app.on_processes_host_selected)
        
        ttk.Button(host_frame, text="Refresh Processes", 
                  command=self.app.refresh_processes).pack(side=tk.LEFT)
    
    def create_summary_frame(self, parent):
        summary_frame = ttk.Frame(parent)
        summary_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.app.processes_summary_label = ttk.Label(summary_frame, text="", 
                                                    font=("Arial", 10, "bold"))
        self.app.processes_summary_label.pack(side=tk.LEFT)
        
        self.app.processes_stats_label = ttk.Label(summary_frame, text="")
        self.app.processes_stats_label.pack(side=tk.RIGHT)
    
    def create_processes_notebook(self, parent):
        self.processes_notebook = ttk.Notebook(parent)
        self.processes_notebook.pack(fill=tk.BOTH, expand=True)
        
        cpu_processes_frame = ttk.Frame(self.processes_notebook)
        self.processes_notebook.add(cpu_processes_frame, text="🔥 Top 20 by CPU")
        
        memory_processes_frame = ttk.Frame(self.processes_notebook)
        self.processes_notebook.add(memory_processes_frame, text="🧠 Top 20 by Memory")
        
        self.create_processes_tree(cpu_processes_frame, "cpu")
        self.create_processes_tree(memory_processes_frame, "memory")
    
    def create_processes_tree(self, parent_frame, process_type):
        columns = ("Rank", "PID", "User", "CPU%", "Memory%", "VSZ", "RSS", "TTY", "STAT", "START", "TIME", "Command")
        column_widths = {
            "Rank": 50, "PID": 70, "User": 80, "CPU%": 60, "Memory%": 70,
            "VSZ": 80, "RSS": 80, "TTY": 60, "STAT": 60, "START": 80, "TIME": 80, "Command": 300
        }
        
        tree_component = TreeViewComponent(parent_frame, columns, column_widths)
        tree = tree_component.setup_ui()
        
        tag_configs = {
            "high": {"background": "#ffcccc", "foreground": "#800000"},
            "medium": {"background": "#ffffcc", "foreground": "#805500"},
            "normal": {"background": "#ffffff", "foreground": "#000000"}
        }
        tree_component.configure_tags(tag_configs)
        
        if process_type == "cpu":
            self.app.cpu_processes_tree = tree
            self.cpu_processes_tree = tree_component
        else:
            self.app.memory_processes_tree = tree
            self.memory_processes_tree = tree_component
    
    def populate_processes_tree(self, tree_component, processes, process_type, app):
        tree_component.clear()
        
        if not processes:
            tree_component.insert_item(["", "", "", "", "", "", "", "", "", "", "", "No process data available"])
            return
        
        for rank, process in enumerate(processes, 1):
            tags = []
            if process_type == "cpu":
                try:
                    cpu_usage = float(process.get('cpu', 0))
                    cpu_high = app.cpu_high_threshold.get()
                    cpu_med = app.cpu_medium_threshold.get()
                    
                    if cpu_usage >= cpu_high:
                        tags = ["high"]
                    elif cpu_usage >= cpu_med:
                        tags = ["medium"]
                    else:
                        tags = ["normal"]
                except:
                    tags = ["normal"]
            else:
                try:
                    mem_usage = float(process.get('memory', 0))
                    mem_high = app.memory_high_threshold.get()
                    mem_med = app.memory_medium_threshold.get()
                    
                    if mem_usage >= mem_high:
                        tags = ["high"]
                    elif mem_usage >= mem_med:
                        tags = ["medium"]
                    else:
                        tags = ["normal"]
                except:
                    tags = ["normal"]
            
            command = process.get('command', '')
            if len(command) > 100:
                command = command[:97] + "..."
            
            tree_component.insert_item([
                rank,
                process.get('pid', 'N/A'),
                process.get('user', 'N/A'),
                process.get('cpu', 'N/A'),
                process.get('memory', 'N/A'),
                process.get('vsz', 'N/A'),
                process.get('rss', 'N/A'),
                process.get('tty', 'N/A'),
                process.get('stat', 'N/A'),
                process.get('start', 'N/A'),
                process.get('time', 'N/A'),
                command
            ], tags)
    
    def update_processes_display(self, selected_host, processes_data):
        if not selected_host or not processes_data or selected_host not in processes_data:
            self.app.processes_summary_label.config(text="Please select a host to view processes")
            self.app.processes_stats_label.config(text="")
            
            if hasattr(self, 'cpu_processes_tree'):
                self.cpu_processes_tree.clear()
            if hasattr(self, 'memory_processes_tree'):
                self.memory_processes_tree.clear()
            return
        
        processes_info = processes_data[selected_host]
        
        cpu_processes = processes_info.get('cpu_processes', [])
        memory_processes = processes_info.get('memory_processes', [])
        timestamp = processes_info.get('timestamp', 'Unknown')
        
        self.app.processes_summary_label.config(
            text=f"Top Processes for {selected_host} - Last Updated: {timestamp}"
        )
        
        self.app.processes_stats_label.config(
            text=f"CPU Processes: {len(cpu_processes)} | Memory Processes: {len(memory_processes)}"
        )
        
        self.populate_processes_tree(self.cpu_processes_tree, cpu_processes, "cpu", self.app)
        self.populate_processes_tree(self.memory_processes_tree, memory_processes, "memory", self.app)
