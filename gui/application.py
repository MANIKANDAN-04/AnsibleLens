import tkinter as tk
from tkinter import ttk, messagebox
import threading
import os
import subprocess
from datetime import datetime

from core.data_manager import AnsibleDataManager
from utils.export_manager import ExportManager
from gui.filesystem_section import FilesystemSection
from gui.updates_section import UpdatesSection
from gui.processes_section import ProcessesSection
from gui.raw_output_section import RawOutputSection


class AnsibleSystemMonitor:
    
    def __init__(self, root):
        self.root = root
        self.root.title("Ansible System Monitor - Universal Linux Edition")
        self.root.geometry("1500x950")
        self.root.minsize(1100, 700)
        
        self.data_manager = AnsibleDataManager()
        self.export_manager = ExportManager(self.data_manager)
        
        self.hosts_data = {}
        self.updates_data = {}
        self.processes_data = {}
        self.refresh_interval = 30
        self.auto_refresh = tk.BooleanVar(value=True)
        self.is_refreshing = False
        
        self.critical_threshold = tk.IntVar(value=90)
        self.warning_threshold = tk.IntVar(value=75)
        
        self.cpu_high_threshold = tk.IntVar(value=50)
        self.cpu_medium_threshold = tk.IntVar(value=20)
        self.memory_high_threshold = tk.IntVar(value=10)
        self.memory_medium_threshold = tk.IntVar(value=5)
        
        self.refresh_options = {
            "10 seconds": 10,
            "15 seconds": 15,
            "30 seconds": 30,
            "45 seconds": 45,
            "1 minute": 60,
            "2 minutes": 120,
            "5 minutes": 300,
            "10 minutes": 600,
            "15 minutes": 900,
            "30 minutes": 1800
        }
        self.refresh_interval_var = tk.StringVar(value="30 seconds")
        
        self.main_notebook = None
        self.filesystem_section = None
        self.updates_section = None
        self.processes_section = None
        self.raw_output_section = None
        
        self.overview_tree = None
        self.details_tree = None
        self.updates_tree = None
        self.cpu_processes_tree = None
        self.memory_processes_tree = None
        self.raw_text = None
        
        self.refresh_btn = None
        self.status_label = None
        self.last_updated_label = None
        self.auto_refresh_cb = None
        self.interval_combo = None
        
        self.host_var = None
        self.host_combo = None
        self.updates_host_var = None
        self.updates_host_combo = None
        self.processes_host_var = None
        self.processes_host_combo = None
        
        self.host_summary_label = None
        self.host_status_label = None
        self.updates_host_summary_label = None
        self.processes_summary_label = None
        self.processes_stats_label = None
        
        self.regular_updates_text = None
        self.security_updates_text = None
        
        self.setup_ui()
        self.on_interval_change()
        self.refresh_data()
        if self.auto_refresh.get():
            self.schedule_auto_refresh()
    
    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(2, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        self.create_header(main_frame)
        self.create_controls(main_frame)
        
        self.main_notebook = ttk.Notebook(main_frame)
        self.main_notebook.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.filesystem_section = FilesystemSection(self.main_notebook, self)
        self.updates_section = UpdatesSection(self.main_notebook, self)
        self.processes_section = ProcessesSection(self.main_notebook, self)
        self.raw_output_section = RawOutputSection(self.main_notebook, self)
        
        self.main_notebook.bind("<<NotebookTabChanged>>", self.on_main_tab_changed)
    
    def create_header(self, parent):
        title_label = ttk.Label(parent, text="Ansible System Monitor - Universal Linux Edition", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
    
    def create_controls(self, parent):
        control_frame = ttk.Frame(parent)
        control_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        left_controls = ttk.Frame(control_frame)
        left_controls.pack(side=tk.LEFT)
        
        self.refresh_btn = ttk.Button(left_controls, text="Refresh Now", 
                                     command=self.manual_refresh)
        self.refresh_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.create_auto_refresh_controls(left_controls)
        
        self.status_label = ttk.Label(left_controls, text="Ready")
        self.status_label.pack(side=tk.LEFT, padx=(10, 0))
        
        right_controls = ttk.Frame(control_frame)
        right_controls.pack(side=tk.RIGHT)
        
        self.create_export_controls(right_controls)
        
        self.last_updated_label = ttk.Label(right_controls, text="")
        self.last_updated_label.pack(side=tk.RIGHT)
    
    def create_auto_refresh_controls(self, parent):
        auto_refresh_frame = ttk.LabelFrame(parent, text="Auto Refresh", padding="5")
        auto_refresh_frame.pack(side=tk.LEFT, padx=(0, 10))
        
        self.auto_refresh_cb = ttk.Checkbutton(auto_refresh_frame, text="Enable", 
                                         variable=self.auto_refresh,
                                         command=self.toggle_auto_refresh)
        self.auto_refresh_cb.grid(row=0, column=0, padx=(0, 5))
        
        ttk.Label(auto_refresh_frame, text="Every:").grid(row=0, column=1, padx=(0, 5))
        
        self.interval_combo = ttk.Combobox(auto_refresh_frame, 
                                          textvariable=self.refresh_interval_var,
                                          values=list(self.refresh_options.keys()),
                                          state="readonly", width=12)
        self.interval_combo.grid(row=0, column=2)
        self.interval_combo.bind("<<ComboboxSelected>>", self.on_interval_change)
    
    def create_export_controls(self, parent):
        export_frame = ttk.LabelFrame(parent, text="Export Data", padding="5")
        export_frame.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(export_frame, text="Export CSV", command=self.export_csv).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(export_frame, text="Export Report", command=self.export_report).pack(side=tk.LEFT)
    
    def on_main_tab_changed(self, event=None):
        selected_tab = self.main_notebook.tab(self.main_notebook.select(), "text")
    
    def manual_refresh(self):
        if not self.is_refreshing:
            threading.Thread(target=self.refresh_data, daemon=True).start()
    
    def refresh_data(self):
        if self.is_refreshing:
            return
            
        self.is_refreshing = True
        self.root.after(0, lambda: self.status_label.config(text="Refreshing..."))
        self.root.after(0, lambda: self.refresh_btn.config(state="disabled"))
        
        try:
            result = self.data_manager.run_ansible_command()
            
            if result:
                self.root.after(0, lambda: self.update_ui(result))
                self.root.after(0, lambda: self.status_label.config(text="Ready"))
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.root.after(0, lambda: self.last_updated_label.config(text=f"Last updated: {timestamp}"))
            else:
                self.root.after(0, lambda: self.status_label.config(text="Failed to fetch data"))
                
        except Exception as e:
            print(f"Exception in refresh_data: {e}")
            self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to refresh data: {str(e)}"))
            self.root.after(0, lambda: self.status_label.config(text="Error"))
        finally:
            self.is_refreshing = False
            self.root.after(0, lambda: self.refresh_btn.config(state="normal"))
    
    def refresh_processes(self):
        if not self.is_refreshing:
            threading.Thread(target=self.refresh_processes_data, daemon=True).start()
    
    def refresh_processes_data(self):
        selected_host = self.processes_host_var.get()
        if not selected_host:
            messagebox.showwarning("No Host Selected", "Please select a host first.")
            return
        
        self.is_refreshing = True
        self.root.after(0, lambda: self.processes_summary_label.config(text="Refreshing processes..."))
        
        try:
            processes_cmd = ["ansible", selected_host, "-m", "shell", "-a", 
                           "echo 'CPU_PROCESSES_START:'; ps aux --sort=-%cpu | head -21; echo 'CPU_PROCESSES_END:'; echo 'MEMORY_PROCESSES_START:'; ps aux --sort=-%mem | head -21; echo 'MEMORY_PROCESSES_END:'; echo 'TIMESTAMP:'; date '+%Y-%m-%d %H:%M:%S'"]
            
            processes_result = subprocess.run(processes_cmd, capture_output=True, text=True, timeout=60)
            
            if processes_result.returncode == 0:
                processes_data = self.data_manager.parse_processes_output(processes_result.stdout)
                if hasattr(self, 'processes_data'):
                    self.processes_data.update(processes_data)
                else:
                    self.processes_data = processes_data
                
                self.root.after(0, lambda: self.on_processes_host_selected())
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.root.after(0, lambda: self.last_updated_label.config(text=f"Last updated: {timestamp}"))
            else:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to refresh processes: {processes_result.stderr}"))
                
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to refresh processes: {str(e)}"))
        finally:
            self.is_refreshing = False
    
    def update_ui(self, data):
        self.hosts_data = data['hosts_data']
        
        if 'updates_data' in data:
            self.updates_data = data['updates_data']
        
        if 'processes_data' in data:
            self.processes_data = data['processes_data']
        
        if self.filesystem_section:
            self.filesystem_section.update_overview_tree(
                self.hosts_data, 
                self.critical_threshold.get(), 
                self.warning_threshold.get()
            )
        
        if self.updates_section:
            self.updates_section.update_updates_tree(self.updates_data)
        
        self.update_host_combos()
        
        if self.raw_output_section:
            self.raw_output_section.update_raw_output(data)
        
        self.on_host_selected()
        if hasattr(self, 'updates_host_var') and self.updates_host_var.get():
            self.on_updates_host_selected()
        if hasattr(self, 'processes_host_var') and self.processes_host_var.get():
            self.on_processes_host_selected()
    
    def update_host_combos(self):
        hosts = list(self.hosts_data.keys())
        
        if self.host_combo:
            current_selection = self.host_var.get()
            self.host_combo['values'] = hosts
            if current_selection in hosts:
                self.host_combo.set(current_selection)
            elif hosts and not current_selection:
                self.host_combo.set(hosts[0])
        
        if hasattr(self, 'updates_data') and self.updates_data:
            updates_hosts = list(self.updates_data.keys())
            if self.updates_host_combo:
                self.updates_host_combo['values'] = updates_hosts
                current_updates_selection = self.updates_host_var.get()
                if current_updates_selection in updates_hosts:
                    pass
                elif updates_hosts and not current_updates_selection:
                    self.updates_host_var.set(updates_hosts[0])
                    self.on_updates_host_selected()
        
        if hasattr(self, 'processes_data') and self.processes_data:
            processes_hosts = list(self.processes_data.keys())
            if self.processes_host_combo:
                self.processes_host_combo['values'] = processes_hosts
                current_processes_selection = self.processes_host_var.get()
                if current_processes_selection in processes_hosts:
                    pass
                elif processes_hosts and not current_processes_selection:
                    self.processes_host_var.set(processes_hosts[0])
                    self.on_processes_host_selected()
    
    def on_host_selected(self, event=None):
        if self.filesystem_section and self.host_var:
            self.filesystem_section.update_details_view(
                self.host_var.get(),
                self.hosts_data,
                self.critical_threshold.get(),
                self.warning_threshold.get()
            )
    
    def on_updates_host_selected(self, event=None):
        if self.updates_section and hasattr(self, 'updates_host_var'):
            self.updates_section.update_host_details(
                self.updates_host_var.get(),
                self.updates_data
            )
    
    def on_processes_host_selected(self, event=None):
        if self.processes_section and hasattr(self, 'processes_host_var'):
            self.processes_section.update_processes_display(
                self.processes_host_var.get(),
                self.processes_data
            )
    
    def toggle_auto_refresh(self):
        if self.auto_refresh.get():
            self.schedule_auto_refresh()
        else:
            if hasattr(self, 'after_id'):
                self.root.after_cancel(self.after_id)
    
    def on_interval_change(self, event=None):
        selected_interval = self.refresh_interval_var.get()
        self.refresh_interval = self.refresh_options[selected_interval]
        
        if self.auto_refresh.get():
            if hasattr(self, 'after_id'):
                self.root.after_cancel(self.after_id)
            self.schedule_auto_refresh()
        
        if self.auto_refresh_cb:
            self.auto_refresh_cb.config(text=f"Enable ({selected_interval})")
    
    def schedule_auto_refresh(self):
        if self.auto_refresh.get():
            self.after_id = self.root.after(self.refresh_interval * 1000, self.auto_refresh_data)
    
    def auto_refresh_data(self):
        if self.auto_refresh.get() and not self.is_refreshing:
            threading.Thread(target=self.refresh_data, daemon=True).start()
        if self.auto_refresh.get():
            self.schedule_auto_refresh()
    
    def on_threshold_change(self):
        critical_val = self.critical_threshold.get()
        warning_val = self.warning_threshold.get()
        
        if warning_val >= critical_val:
            self.warning_threshold.set(critical_val - 1)
    
    def apply_thresholds(self):
        critical_val = self.critical_threshold.get()
        warning_val = self.warning_threshold.get()
        
        if warning_val >= critical_val:
            messagebox.showerror("Invalid Thresholds", 
                               f"Warning threshold ({warning_val}%) must be less than critical threshold ({critical_val}%)")
            return
        
        if critical_val <= 0 or warning_val <= 0:
            messagebox.showerror("Invalid Thresholds", "Thresholds must be greater than 0%")
            return
        
        if self.hosts_data and self.filesystem_section:
            self.filesystem_section.update_overview_tree(
                self.hosts_data, critical_val, warning_val)
            self.on_host_selected()
        
        messagebox.showinfo("Thresholds Updated", 
                          f"New thresholds applied:\nCritical: ≥{critical_val}%\nWarning: ≥{warning_val}%")
    
    def on_process_threshold_change(self):
        cpu_high = self.cpu_high_threshold.get()
        cpu_med = self.cpu_medium_threshold.get()
        mem_high = self.memory_high_threshold.get()
        mem_med = self.memory_medium_threshold.get()
        
        if cpu_med >= cpu_high:
            self.cpu_medium_threshold.set(cpu_high - 1)
        if mem_med >= mem_high:
            self.memory_medium_threshold.set(mem_high - 1)
    
    def apply_process_thresholds(self):
        cpu_high = self.cpu_high_threshold.get()
        cpu_med = self.cpu_medium_threshold.get()
        mem_high = self.memory_high_threshold.get()
        mem_med = self.memory_medium_threshold.get()
        
        if cpu_med >= cpu_high:
            messagebox.showerror("Invalid Thresholds", 
                               f"CPU Medium threshold ({cpu_med}%) must be less than CPU High threshold ({cpu_high}%)")
            return
        
        if mem_med >= mem_high:
            messagebox.showerror("Invalid Thresholds", 
                               f"Memory Medium threshold ({mem_med}%) must be less than Memory High threshold ({mem_high}%)")
            return
        
        if any(val <= 0 for val in [cpu_high, cpu_med, mem_high, mem_med]):
            messagebox.showerror("Invalid Thresholds", "All thresholds must be greater than 0%")
            return
        
        if hasattr(self, 'processes_data') and self.processes_data:
            self.on_processes_host_selected()
        
        messagebox.showinfo("Process Thresholds Updated", 
                          f"New process thresholds applied:\nCPU High: ≥{cpu_high}%, Medium: ≥{cpu_med}%\nMemory High: ≥{mem_high}%, Medium: ≥{mem_med}%")
    
    def export_csv(self):
        self.export_manager.export_csv(
            self.hosts_data,
            self.updates_data,
            self.processes_data,
            self.critical_threshold.get(),
            self.warning_threshold.get()
        )
    
    def export_report(self):
        self.export_manager.export_report(
            self.hosts_data,
            self.updates_data,
            self.processes_data,
            self.critical_threshold.get(),
            self.warning_threshold.get()
        )
