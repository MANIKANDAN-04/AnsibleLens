import tkinter as tk
from tkinter import ttk
from gui.components import TreeViewComponent, TextWidgetComponent, SummaryLabels


class UpdatesSection:
    
    def __init__(self, parent_notebook, app_instance):
        self.parent_notebook = parent_notebook
        self.app = app_instance
        
        self.main_frame = ttk.Frame(self.parent_notebook)
        self.parent_notebook.add(self.main_frame, text="🔄 System Updates")
        
        self.updates_tree = None
        self.regular_updates_text = None
        self.security_updates_text = None
        self.summary_labels = None
        
        self.setup_ui()
    
    def setup_ui(self):
        updates_controls_frame = ttk.Frame(self.main_frame)
        updates_controls_frame.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        updates_info_frame = ttk.LabelFrame(updates_controls_frame, text="System Updates Information", padding="5")
        updates_info_frame.pack(side=tk.LEFT)
        
        ttk.Label(updates_info_frame, text="Monitor pending updates across all systems", 
                 font=("Arial", 9)).pack()
        
        updates_content_frame = ttk.Frame(self.main_frame)
        updates_content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.create_updates_view(updates_content_frame)
    
    def create_updates_view(self, parent_frame):
        summary_frame = ttk.Frame(parent_frame)
        summary_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.summary_labels = SummaryLabels(summary_frame, "System Updates Summary: Loading...")
        labels_frame = self.summary_labels.setup_ui()
        labels_frame.pack(fill=tk.X)
        
        separator = ttk.Separator(parent_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=(0, 5))
        
        overview_frame = ttk.Frame(parent_frame)
        overview_frame.pack(fill=tk.X, pady=(0, 10))
        
        updates_columns = ("Host", "Distribution", "Total Updates", "Security Updates", "Status", "Last Check")
        updates_column_widths = {
            "Host": 120, "Distribution": 150, "Total Updates": 120,
            "Security Updates": 130, "Status": 100, "Last Check": 180
        }
        
        self.updates_tree = TreeViewComponent(overview_frame, updates_columns, updates_column_widths, height=6)
        self.app.updates_tree = self.updates_tree.setup_ui()
        
        tag_configs = {
            "security": {"background": "#ffcccc", "foreground": "#800000"},
            "warning": {"background": "#ffffcc", "foreground": "#805500"},
            "updates": {"background": "#fff3cd", "foreground": "#856404"},
            "uptodate": {"background": "#ccffcc", "foreground": "#005500"}
        }
        self.updates_tree.configure_tags(tag_configs)
        
        details_frame = ttk.LabelFrame(parent_frame, text="Detailed Updates for Selected Host", padding="5")
        details_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        host_select_frame = ttk.Frame(details_frame)
        host_select_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(host_select_frame, text="Select Host:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.app.updates_host_var = tk.StringVar()
        self.app.updates_host_combo = ttk.Combobox(host_select_frame, textvariable=self.app.updates_host_var, 
                                                  state="readonly", width=20)
        self.app.updates_host_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.app.updates_host_combo.bind("<<ComboboxSelected>>", self.app.on_updates_host_selected)
        
        ttk.Button(host_select_frame, text="Refresh Updates", 
                  command=self.app.manual_refresh).pack(side=tk.LEFT, padx=(10, 0))
        
        self.app.updates_host_summary_label = ttk.Label(host_select_frame, text="")
        self.app.updates_host_summary_label.pack(side=tk.RIGHT)
        
        self.updates_notebook = ttk.Notebook(details_frame)
        self.updates_notebook.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        regular_updates_frame = ttk.Frame(self.updates_notebook)
        self.updates_notebook.add(regular_updates_frame, text="All Updates")
        
        security_updates_frame = ttk.Frame(self.updates_notebook)
        self.updates_notebook.add(security_updates_frame, text="Security Updates")
        
        self.regular_updates_text = TextWidgetComponent(regular_updates_frame)
        self.app.regular_updates_text = self.regular_updates_text.setup_ui()
        
        self.security_updates_text = TextWidgetComponent(security_updates_frame)
        self.app.security_updates_text = self.security_updates_text.setup_ui()
        
        self.security_updates_text.configure_tag("security", foreground="#dc3545", font=("Courier", 10, "bold"))
    
    def update_updates_tree(self, updates_data):
        self.updates_tree.clear()
        
        if not updates_data:
            self.summary_labels.update_main("System Updates Summary: No data available")
            self.summary_labels.update_stats("")
            return
        
        total_hosts = len(updates_data)
        total_updates_count = 0
        total_security_count = 0
        hosts_with_updates = 0
        hosts_with_security = 0
        
        for host, updates_info in updates_data.items():
            total_updates = updates_info.get('total_updates', 0)
            security_updates = updates_info.get('security_updates', 0)
            
            total_updates_count += total_updates
            total_security_count += security_updates
            
            if total_updates > 0:
                hosts_with_updates += 1
            if security_updates > 0:
                hosts_with_security += 1
            
            tags = []
            if security_updates > 0:
                tags = ["security"]
            elif total_updates > 10:
                tags = ["warning"]
            elif total_updates > 0:
                tags = ["updates"]
            else:
                tags = ["uptodate"]
            
            self.updates_tree.insert_item([
                host,
                updates_info.get('distro', 'Unknown'),
                total_updates,
                security_updates if security_updates > 0 else '-',
                updates_info.get('status', 'Unknown'),
                updates_info.get('timestamp', 'Unknown')
            ], tags)
        
        self.summary_labels.update_main(f"System Updates Summary: {total_hosts} hosts monitored")
        self.summary_labels.update_stats(f"🔴 Security: {hosts_with_security} hosts ({total_security_count} updates) | 🟡 Regular: {hosts_with_updates} hosts ({total_updates_count} total updates)")
    
    def update_host_details(self, selected_host, updates_data):
        if not selected_host or not updates_data or selected_host not in updates_data:
            self.app.updates_host_summary_label.config(text="")
            self.regular_updates_text.clear()
            self.regular_updates_text.insert_text("Please select a host to view detailed updates.")
            self.security_updates_text.clear()
            self.security_updates_text.insert_text("Please select a host to view security updates.")
            return
        
        updates_info = updates_data[selected_host]
        
        total_updates = updates_info.get('total_updates', 0)
        security_updates = updates_info.get('security_updates', 0)
        distro = updates_info.get('distro', 'Unknown')
        timestamp = updates_info.get('timestamp', 'Unknown')
        
        self.app.updates_host_summary_label.config(
            text=f"{distro} | Total: {total_updates} | Security: {security_updates} | {timestamp}"
        )
        
        packages = updates_info.get('packages', [])
        self.regular_updates_text.clear()
        if packages:
            regular_content = f"All Available Updates for {selected_host}:\n"
            regular_content += "=" * 50 + "\n\n"
            for i, package in enumerate(packages, 1):
                regular_content += f"{i:3d}. {package}\n"
            regular_content += f"\nTotal: {len(packages)} packages available for update"
        else:
            regular_content = f"No updates available for {selected_host}\n\nSystem is up to date!"
        
        self.regular_updates_text.insert_text(regular_content, tk.END)
        
        security_packages = updates_info.get('security_packages', [])
        self.security_updates_text.clear()
        if security_packages:
            security_content = f"Security Updates for {selected_host}:\n"
            security_content += "=" * 50 + "\n\n"
            for i, package in enumerate(security_packages, 1):
                security_content += f"{i:3d}. {package}\n"
            security_content += f"\nTotal: {len(security_packages)} security updates available"
            
            self.security_updates_text.insert_text(security_content, tk.END)
            if hasattr(self.app.security_updates_text, 'tag_add'):
                self.app.security_updates_text.tag_add("security", "1.0", tk.END)
        else:
            security_content = f"No security updates for {selected_host}\n\nNo critical security patches pending."
            self.security_updates_text.insert_text(security_content, tk.END)
