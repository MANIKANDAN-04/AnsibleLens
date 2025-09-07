import tkinter as tk
from tkinter import ttk
from gui.components import TreeViewComponent, ThresholdSettings, SummaryLabels


class FilesystemSection:
    
    def __init__(self, parent_notebook, app_instance):
        self.parent_notebook = parent_notebook
        self.app = app_instance
        
        self.main_frame = ttk.Frame(self.parent_notebook)
        self.parent_notebook.add(self.main_frame, text="📁 Filesystem Monitoring")
        
        self.overview_tree = None
        self.details_tree = None
        self.summary_labels = None
        self.host_summary_labels = None
        self.threshold_settings = None
        
        self.setup_ui()
    
    def setup_ui(self):
        fs_controls_frame = ttk.Frame(self.main_frame)
        fs_controls_frame.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        self.threshold_settings = ThresholdSettings(
            fs_controls_frame,
            "Filesystem Threshold Settings",
            self.app.critical_threshold,
            self.app.warning_threshold,
            self.app.apply_thresholds,
            self.app.on_threshold_change
        )
        threshold_frame = self.threshold_settings.setup_ui()
        threshold_frame.pack(side=tk.LEFT)
        
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.create_overview_tab()
        self.create_details_tab()
    
    def create_overview_tab(self):
        overview_frame = ttk.Frame(self.notebook)
        self.notebook.add(overview_frame, text="Overview")
        
        overview_container = ttk.Frame(overview_frame)
        overview_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        summary_frame = ttk.Frame(overview_container)
        summary_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.summary_labels = SummaryLabels(summary_frame, "Summary: Loading...")
        labels_frame = self.summary_labels.setup_ui()
        labels_frame.pack(fill=tk.X)
        
        separator = ttk.Separator(overview_container, orient='horizontal')
        separator.pack(fill=tk.X, pady=(0, 5))
        
        tree_frame = ttk.Frame(overview_container)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("Host", "Filesystem", "Size", "Used", "Available", "Use%", "Mounted")
        column_widths = {
            "Host": 120, "Filesystem": 200, "Size": 80, "Used": 80, 
            "Available": 80, "Use%": 70, "Mounted": 150
        }
        
        self.overview_tree = TreeViewComponent(tree_frame, columns, column_widths)
        self.app.overview_tree = self.overview_tree.setup_ui()
        
        tag_configs = {
            "critical": {"background": "#ffcccc"},
            "warning": {"background": "#ffffcc"},
            "healthy": {"background": "#ccffcc"}
        }
        self.overview_tree.configure_tags(tag_configs)
    
    def create_details_tab(self):
        details_frame = ttk.Frame(self.notebook)
        self.notebook.add(details_frame, text="Detailed View")
        
        details_container = ttk.Frame(details_frame)
        details_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        select_frame = ttk.Frame(details_container)
        select_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(select_frame, text="Select Host:").pack(side=tk.LEFT)
        
        self.app.host_var = tk.StringVar()
        self.app.host_combo = ttk.Combobox(select_frame, textvariable=self.app.host_var, 
                                          state="readonly", width=20)
        self.app.host_combo.pack(side=tk.LEFT, padx=(10, 0))
        self.app.host_combo.bind("<<ComboboxSelected>>", self.app.on_host_selected)
        
        summary_frame = ttk.Frame(details_container)
        summary_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.app.host_summary_label = ttk.Label(summary_frame, text="Host Summary", 
                                               font=("Arial", 9, "bold"))
        self.app.host_summary_label.pack(anchor=tk.W)
        
        self.app.host_status_label = ttk.Label(summary_frame, text="Status")
        self.app.host_status_label.pack(anchor=tk.W, pady=(2, 0))
        
        separator = ttk.Separator(details_container, orient='horizontal')
        separator.pack(fill=tk.X, pady=(5, 5))
        
        table_frame = ttk.Frame(details_container)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("Filesystem", "Size", "Used", "Available", "Use%", "Mounted On", "Status")
        column_widths = {
            "Filesystem": 200, "Size": 80, "Used": 80, "Available": 80,
            "Use%": 70, "Mounted On": 150, "Status": 100
        }
        
        self.details_tree = TreeViewComponent(table_frame, columns, column_widths, height=15)
        self.app.details_tree = self.details_tree.setup_ui()
        
        tag_configs = {
            "critical": {"background": "#ffcccc", "foreground": "#800000"},
            "warning": {"background": "#ffffcc", "foreground": "#805500"},
            "healthy": {"background": "#ccffcc", "foreground": "#005500"}
        }
        self.details_tree.configure_tags(tag_configs)
    
    def update_overview_tree(self, hosts_data, critical_threshold, warning_threshold):
        self.overview_tree.clear()
        
        total_hosts = len(hosts_data)
        total_filesystems = 0
        critical_count = 0
        warning_count = 0
        healthy_count = 0
        
        for host, filesystems in hosts_data.items():
            total_filesystems += len(filesystems)
            for fs in filesystems:
                use_percent_str = fs['use_percent'].rstrip('%')
                try:
                    use_percent = int(use_percent_str) if use_percent_str.isdigit() else 0
                except:
                    use_percent = 0
                
                tags = []
                if use_percent >= critical_threshold:
                    tags = ["critical"]
                    critical_count += 1
                elif use_percent >= warning_threshold:
                    tags = ["warning"]
                    warning_count += 1
                else:
                    tags = ["healthy"]
                    healthy_count += 1
                
                self.overview_tree.insert_item([
                    host, fs['filesystem'], fs['size'], fs['used'], 
                    fs['available'], fs['use_percent'], fs['mounted_on']
                ], tags)
        
        self.summary_labels.update_main(f"Total Servers: {total_hosts} | Total Filesystems: {total_filesystems}")
        self.summary_labels.update_stats(f"🔴 Critical (≥{critical_threshold}%): {critical_count} | 🟡 Warning (≥{warning_threshold}%): {warning_count} | 🟢 Healthy (<{warning_threshold}%): {healthy_count}")
    
    def update_details_view(self, selected_host, hosts_data, critical_threshold, warning_threshold):
        if not selected_host or selected_host not in hosts_data:
            self.details_tree.clear()
            self.app.host_summary_label.config(text="Please select a host from the dropdown above")
            self.app.host_status_label.config(text="")
            return
        
        from datetime import datetime
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        filesystems = hosts_data[selected_host]
        
        self.details_tree.clear()
        
        if not filesystems:
            self.app.host_summary_label.config(text=f"Host: {selected_host} | No filesystem data available")
            self.app.host_status_label.config(text="")
            return
        
        critical_count = 0
        warning_count = 0
        healthy_count = 0
        
        for fs in filesystems:
            use_percent_str = fs['use_percent'].rstrip('%')
            try:
                use_percent = int(use_percent_str) if use_percent_str.isdigit() else 0
            except:
                use_percent = 0
            
            if use_percent >= critical_threshold:
                status = "🔴 CRITICAL"
                tags = ["critical"]
                critical_count += 1
            elif use_percent >= warning_threshold:
                status = "🟡 WARNING"
                tags = ["warning"]
                warning_count += 1
            else:
                status = "🟢 HEALTHY"
                tags = ["healthy"]
                healthy_count += 1
            
            self.details_tree.insert_item([
                fs['filesystem'], fs['size'], fs['used'], fs['available'],
                fs['use_percent'], fs['mounted_on'], status
            ], tags)
        
        total_fs = len(filesystems)
        self.app.host_summary_label.config(
            text=f"Host: {selected_host} | Total Filesystems: {total_fs} | Last Updated: {current_time} | Thresholds: Critical ≥{critical_threshold}%, Warning ≥{warning_threshold}%"
        )
        
        status_parts = []
        if critical_count > 0:
            status_parts.append(f"🔴 Critical (≥{critical_threshold}%): {critical_count}")
        if warning_count > 0:
            status_parts.append(f"🟡 Warning (≥{warning_threshold}%): {warning_count}")
        if healthy_count > 0:
            status_parts.append(f"🟢 Healthy (<{warning_threshold}%): {healthy_count}")
        
        status_text = " | ".join(status_parts) if status_parts else "No filesystems found"
        self.app.host_status_label.config(text=status_text)
