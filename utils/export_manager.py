import csv
import os
import tempfile
from datetime import datetime
from typing import Dict, Any
try:
    from tkinter import messagebox, filedialog
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False


class ExportManager:
    
    def __init__(self, data_manager):
        self.data_manager = data_manager
    
    def export_csv(self, hosts_data: Dict, updates_data: Dict, processes_data: Dict, 
                   critical_threshold: int, warning_threshold: int) -> None:
        if not GUI_AVAILABLE:
            raise RuntimeError("GUI not available for export dialog")
            
        if not hosts_data:
            messagebox.showwarning("No Data", "No data available to export. Please refresh first.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Export Filesystem Data to CSV",
            initialfile=f"ansible_filesystem_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
        
        if filename:
            try:
                with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    
                    headers = ["Host", "Filesystem", "Size", "Used", "Available", "Use%", "Mounted On", "Status"]
                    writer.writerow(headers)
                    
                    for host, filesystems in hosts_data.items():
                        for fs in filesystems:
                            use_percent_str = fs['use_percent'].rstrip('%')
                            try:
                                use_percent = int(use_percent_str) if use_percent_str.isdigit() else 0
                            except:
                                use_percent = 0
                            
                            if use_percent >= critical_threshold:
                                status = "CRITICAL"
                            elif use_percent >= warning_threshold:
                                status = "WARNING"
                            else:
                                status = "HEALTHY"
                            
                            writer.writerow([
                                host,
                                fs['filesystem'],
                                fs['size'],
                                fs['used'],
                                fs['available'],
                                fs['use_percent'],
                                fs['mounted_on'],
                                status
                            ])
                    
                    if updates_data:
                        writer.writerow([])
                        writer.writerow(["=== SYSTEM UPDATES ==="])
                        writer.writerow(["Host", "Distribution", "Total Updates", "Security Updates", "Status", "Last Check"])
                        
                        for host, updates_info in updates_data.items():
                            writer.writerow([
                                host,
                                updates_info.get('distro', 'Unknown'),
                                updates_info.get('total_updates', 0),
                                updates_info.get('security_updates', 0),
                                updates_info.get('status', 'Unknown'),
                                updates_info.get('timestamp', 'Unknown')
                            ])
                    
                    if processes_data:
                        writer.writerow([])
                        writer.writerow(["=== TOP PROCESSES BY CPU ==="])
                        writer.writerow(["Host", "Rank", "PID", "User", "CPU%", "Memory%", "VSZ", "RSS", "TTY", "STAT", "START", "TIME", "Command"])
                        
                        for host, processes_info in processes_data.items():
                            cpu_processes = processes_info.get('cpu_processes', [])
                            for rank, process in enumerate(cpu_processes, 1):
                                writer.writerow([
                                    host,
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
                                    process.get('command', 'N/A')
                                ])
                        
                        writer.writerow([])
                        writer.writerow(["=== TOP PROCESSES BY MEMORY ==="])
                        writer.writerow(["Host", "Rank", "PID", "User", "CPU%", "Memory%", "VSZ", "RSS", "TTY", "STAT", "START", "TIME", "Command"])
                        
                        for host, processes_info in processes_data.items():
                            memory_processes = processes_info.get('memory_processes', [])
                            for rank, process in enumerate(memory_processes, 1):
                                writer.writerow([
                                    host,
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
                                    process.get('command', 'N/A')
                                ])
                
                messagebox.showinfo("Export Successful", f"Data exported successfully to:\n{filename}")
                
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export data:\n{str(e)}")
    
    def export_report(self, hosts_data: Dict, updates_data: Dict, processes_data: Dict, 
                      critical_threshold: int, warning_threshold: int) -> None:
        if not hosts_data:
            messagebox.showwarning("No Data", "No data available to export. Please refresh first.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Export System Report",
            initialfile=f"ansible_system_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    f.write("=" * 80 + "\n")
                    f.write("ANSIBLE SYSTEM MONITORING REPORT\n")
                    f.write("=" * 80 + "\n")
                    f.write(f"Generated: {timestamp}\n")
                    f.write(f"Monitoring System: Ansible-based Infrastructure Monitor\n")
                    f.write("=" * 80 + "\n\n")
                    
                    total_hosts = len(hosts_data)
                    total_filesystems = sum(len(fs_list) for fs_list in hosts_data.values())
                    
                    critical_count = 0
                    warning_count = 0
                    healthy_count = 0
                    
                    for host, filesystems in hosts_data.items():
                        for fs in filesystems:
                            use_percent_str = fs['use_percent'].rstrip('%')
                            try:
                                use_percent = int(use_percent_str) if use_percent_str.isdigit() else 0
                            except:
                                use_percent = 0
                            
                            if use_percent >= critical_threshold:
                                critical_count += 1
                            elif use_percent >= warning_threshold:
                                warning_count += 1
                            else:
                                healthy_count += 1
                    
                    f.write("SUMMARY\n")
                    f.write("-" * 40 + "\n")
                    f.write(f"Total Hosts Monitored: {total_hosts}\n")
                    f.write(f"Total Filesystems: {total_filesystems}\n")
                    f.write(f"Threshold Settings: Critical ≥{critical_threshold}%, Warning ≥{warning_threshold}%\n")
                    f.write(f"Status Distribution:\n")
                    f.write(f"  • Critical (≥{critical_threshold}%): {critical_count}\n")
                    f.write(f"  • Warning ({warning_threshold}%-{critical_threshold-1}%): {warning_count}\n")
                    f.write(f"  • Healthy (<{warning_threshold}%): {healthy_count}\n\n")
                    
                    f.write("DETAILED FILESYSTEM INFORMATION\n")
                    f.write("=" * 80 + "\n\n")
                    
                    for host, filesystems in sorted(hosts_data.items()):
                        f.write(f"HOST: {host}\n")
                        f.write("-" * 60 + "\n")
                        
                        if not filesystems:
                            f.write("  No filesystem data available\n\n")
                            continue
                        
                        f.write(f"{'Filesystem':<25} {'Size':<8} {'Used':<8} {'Avail':<8} {'Use%':<6} {'Status':<10} {'Mounted On'}\n")
                        f.write("-" * 80 + "\n")
                        
                        for fs in filesystems:
                            use_percent_str = fs['use_percent'].rstrip('%')
                            try:
                                use_percent = int(use_percent_str) if use_percent_str.isdigit() else 0
                            except:
                                use_percent = 0
                            
                            if use_percent >= critical_threshold:
                                status = "CRITICAL"
                            elif use_percent >= warning_threshold:
                                status = "WARNING"
                            else:
                                status = "HEALTHY"
                            
                            f.write(f"{fs['filesystem']:<25} {fs['size']:<8} {fs['used']:<8} {fs['available']:<8} {fs['use_percent']:<6} {status:<10} {fs['mounted_on']}\n")
                        
                        f.write("\n")
                    
                    if updates_data:
                        f.write("SYSTEM UPDATES INFORMATION\n")
                        f.write("=" * 80 + "\n\n")
                        
                        total_updates_count = sum(info.get('total_updates', 0) for info in updates_data.values())
                        total_security_count = sum(info.get('security_updates', 0) for info in updates_data.values())
                        hosts_with_updates = sum(1 for info in updates_data.values() if info.get('total_updates', 0) > 0)
                        hosts_with_security = sum(1 for info in updates_data.values() if info.get('security_updates', 0) > 0)
                        
                        f.write("UPDATES SUMMARY\n")
                        f.write("-" * 40 + "\n")
                        f.write(f"Total Hosts with Updates: {hosts_with_updates}/{len(updates_data)}\n")
                        f.write(f"Total Hosts with Security Updates: {hosts_with_security}/{len(updates_data)}\n")
                        f.write(f"Total Available Updates: {total_updates_count}\n")
                        f.write(f"Total Security Updates: {total_security_count}\n\n")
                        
                        f.write("DETAILED UPDATES BY HOST\n")
                        f.write("-" * 60 + "\n")
                        f.write(f"{'Host':<20} {'Distribution':<15} {'Total':<8} {'Security':<8} {'Status':<15} {'Last Check'}\n")
                        f.write("-" * 80 + "\n")
                        
                        for host, updates_info in sorted(updates_data.items()):
                            f.write(f"{host:<20} {updates_info.get('distro', 'Unknown'):<15} {updates_info.get('total_updates', 0):<8} {updates_info.get('security_updates', 0):<8} {updates_info.get('status', 'Unknown'):<15} {updates_info.get('timestamp', 'Unknown')}\n")
                        
                        f.write("\n")
                    
                    if processes_data:
                        f.write("TOP PROCESSES INFORMATION\n")
                        f.write("=" * 80 + "\n\n")
                        
                        total_hosts_with_processes = len(processes_data)
                        
                        f.write("PROCESSES SUMMARY\n")
                        f.write("-" * 40 + "\n")
                        f.write(f"Total Hosts with Process Data: {total_hosts_with_processes}\n")
                        f.write(f"Top 20 processes by CPU and Memory usage monitored\n\n")
                        
                        for host, processes_info in sorted(processes_data.items()):
                            f.write(f"HOST: {host}\n")
                            f.write("-" * 60 + "\n")
                            timestamp = processes_info.get('timestamp', 'Unknown')
                            f.write(f"Last Update: {timestamp}\n\n")
                            
                            cpu_processes = processes_info.get('cpu_processes', [])
                            if cpu_processes:
                                f.write("TOP 20 PROCESSES BY CPU USAGE:\n")
                                f.write(f"{'Rank':<4} {'PID':<8} {'User':<10} {'CPU%':<6} {'Mem%':<6} {'Command':<50}\n")
                                f.write("-" * 84 + "\n")
                                
                                for rank, process in enumerate(cpu_processes[:20], 1):
                                    command = process.get('command', 'N/A')
                                    if len(command) > 50:
                                        command = command[:47] + "..."
                                    f.write(f"{rank:<4} {process.get('pid', 'N/A'):<8} {process.get('user', 'N/A'):<10} {process.get('cpu', 'N/A'):<6} {process.get('memory', 'N/A'):<6} {command}\n")
                                f.write("\n")
                            
                            memory_processes = processes_info.get('memory_processes', [])
                            if memory_processes:
                                f.write("TOP 20 PROCESSES BY MEMORY USAGE:\n")
                                f.write(f"{'Rank':<4} {'PID':<8} {'User':<10} {'CPU%':<6} {'Mem%':<6} {'Command':<50}\n")
                                f.write("-" * 84 + "\n")
                                
                                for rank, process in enumerate(memory_processes[:20], 1):
                                    command = process.get('command', 'N/A')
                                    if len(command) > 50:
                                        command = command[:47] + "..."
                                    f.write(f"{rank:<4} {process.get('pid', 'N/A'):<8} {process.get('user', 'N/A'):<10} {process.get('cpu', 'N/A'):<6} {process.get('memory', 'N/A'):<6} {command}\n")
                                f.write("\n")
                            
                            f.write("\n")
                    
                    f.write("=" * 80 + "\n")
                    f.write("Report generated by Ansible System Monitor\n")
                    f.write(f"Export time: {timestamp}\n")
                    f.write("=" * 80 + "\n")
                
                messagebox.showinfo("Export Successful", f"Report exported successfully to:\n{filename}")
                
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export report:\n{str(e)}")

    def export_csv_web(self, hosts_data: Dict, updates_data: Dict, processes_data: Dict, 
                      critical_threshold: int, warning_threshold: int) -> str:
        """Export data to CSV for web interface"""
        if not hosts_data:
            raise ValueError("No data available to export")
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        temp_dir = tempfile.gettempdir()
        filename = os.path.join(temp_dir, f"ansible_filesystem_data_{timestamp}.csv")
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Filesystem data
            headers = ["Host", "Filesystem", "Size", "Used", "Available", "Use%", "Mounted On", "Status"]
            writer.writerow(headers)
            
            for host, filesystems in hosts_data.items():
                for fs in filesystems:
                    use_percent_str = fs['use_percent'].rstrip('%')
                    try:
                        use_percent = int(use_percent_str) if use_percent_str.isdigit() else 0
                    except:
                        use_percent = 0
                    
                    if use_percent >= critical_threshold:
                        status = "CRITICAL"
                    elif use_percent >= warning_threshold:
                        status = "WARNING"
                    else:
                        status = "HEALTHY"
                    
                    writer.writerow([
                        host,
                        fs['filesystem'],
                        fs['size'],
                        fs['used'],
                        fs['available'],
                        fs['use_percent'],
                        fs['mounted_on'],
                        status
                    ])
            
            # Updates data
            if updates_data:
                writer.writerow([])
                writer.writerow(["=== SYSTEM UPDATES ==="])
                writer.writerow(["Host", "Distribution", "Total Updates", "Security Updates", "Status", "Last Check"])
                
                for host, updates_info in updates_data.items():
                    writer.writerow([
                        host,
                        updates_info.get('distro', 'Unknown'),
                        updates_info.get('total_updates', 0),
                        updates_info.get('security_updates', 0),
                        updates_info.get('status', 'Unknown'),
                        updates_info.get('timestamp', 'Unknown')
                    ])
            
            # Processes data
            if processes_data:
                writer.writerow([])
                writer.writerow(["=== TOP PROCESSES BY CPU ==="])
                writer.writerow(["Host", "Rank", "PID", "User", "CPU%", "Memory%", "Command"])
                
                for host, processes_info in processes_data.items():
                    cpu_processes = processes_info.get('cpu_processes', [])
                    for rank, process in enumerate(cpu_processes, 1):
                        writer.writerow([
                            host,
                            rank,
                            process.get('pid', 'N/A'),
                            process.get('user', 'N/A'),
                            process.get('cpu', 'N/A'),
                            process.get('memory', 'N/A'),
                            process.get('command', 'N/A')[:50] + '...' if len(process.get('command', '')) > 50 else process.get('command', 'N/A')
                        ])
        
        return filename

    def export_report_web(self, hosts_data: Dict, updates_data: Dict, processes_data: Dict, 
                         critical_threshold: int, warning_threshold: int) -> str:
        """Export comprehensive report for web interface"""
        if not hosts_data:
            raise ValueError("No data available to export")
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        temp_dir = tempfile.gettempdir()
        filename = os.path.join(temp_dir, f"ansible_system_report_{timestamp}.txt")
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("ANSIBLE SYSTEM MONITOR - COMPREHENSIVE REPORT\n")
            f.write("=" * 80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Thresholds: Critical ≥{critical_threshold}%, Warning ≥{warning_threshold}%\n")
            f.write("=" * 80 + "\n\n")
            
            # Summary
            total_hosts = len(hosts_data)
            critical_hosts = 0
            warning_hosts = 0
            total_filesystems = 0
            
            for host, filesystems in hosts_data.items():
                host_critical = False
                host_warning = False
                
                for fs in filesystems:
                    total_filesystems += 1
                    use_percent_str = fs['use_percent'].rstrip('%')
                    try:
                        use_percent = int(use_percent_str) if use_percent_str.isdigit() else 0
                    except:
                        use_percent = 0
                    
                    if use_percent >= critical_threshold:
                        host_critical = True
                    elif use_percent >= warning_threshold:
                        host_warning = True
                
                if host_critical:
                    critical_hosts += 1
                elif host_warning:
                    warning_hosts += 1
            
            f.write("EXECUTIVE SUMMARY\n")
            f.write("-" * 30 + "\n")
            f.write(f"Total Hosts Monitored: {total_hosts}\n")
            f.write(f"Total Filesystems: {total_filesystems}\n")
            f.write(f"Hosts with Critical Issues: {critical_hosts}\n")
            f.write(f"Hosts with Warnings: {warning_hosts}\n")
            f.write(f"Healthy Hosts: {total_hosts - critical_hosts - warning_hosts}\n\n")
            
            # Updates summary
            if updates_data:
                total_updates = sum(info.get('total_updates', 0) for info in updates_data.values())
                total_security = sum(info.get('security_updates', 0) for info in updates_data.values())
                f.write(f"Total Available Updates: {total_updates}\n")
                f.write(f"Security Updates: {total_security}\n\n")
            
            # Detailed host information
            f.write("DETAILED HOST ANALYSIS\n")
            f.write("=" * 50 + "\n\n")
            
            for host, filesystems in hosts_data.items():
                f.write(f"HOST: {host}\n")
                f.write("-" * (len(host) + 6) + "\n")
                
                # Filesystem info
                f.write("FILESYSTEM USAGE:\n")
                f.write(f"{'Filesystem':<30} {'Size':<10} {'Used':<10} {'Avail':<10} {'Use%':<6} {'Status':<10} {'Mounted'}\n")
                f.write("-" * 90 + "\n")
                
                for fs in filesystems:
                    use_percent_str = fs['use_percent'].rstrip('%')
                    try:
                        use_percent = int(use_percent_str) if use_percent_str.isdigit() else 0
                    except:
                        use_percent = 0
                    
                    if use_percent >= critical_threshold:
                        status = "CRITICAL"
                    elif use_percent >= warning_threshold:
                        status = "WARNING"
                    else:
                        status = "HEALTHY"
                    
                    f.write(f"{fs['filesystem']:<30} {fs['size']:<10} {fs['used']:<10} {fs['available']:<10} {fs['use_percent']:<6} {status:<10} {fs['mounted_on']}\n")
                
                # Updates info
                if host in updates_data:
                    update_info = updates_data[host]
                    f.write(f"\nUPDATES STATUS:\n")
                    f.write(f"Distribution: {update_info.get('distro', 'Unknown')}\n")
                    f.write(f"Total Updates: {update_info.get('total_updates', 0)}\n")
                    f.write(f"Security Updates: {update_info.get('security_updates', 0)}\n")
                    f.write(f"Status: {update_info.get('status', 'Unknown')}\n")
                    f.write(f"Last Check: {update_info.get('timestamp', 'Unknown')}\n")
                
                # Process info
                if host in processes_data:
                    proc_info = processes_data[host]
                    cpu_processes = proc_info.get('cpu_processes', [])
                    memory_processes = proc_info.get('memory_processes', [])
                    
                    if cpu_processes:
                        f.write(f"\nTOP CPU PROCESSES:\n")
                        f.write(f"{'Rank':<4} {'PID':<8} {'User':<10} {'CPU%':<6} {'Mem%':<6} {'Command':<50}\n")
                        f.write("-" * 84 + "\n")
                        
                        for rank, process in enumerate(cpu_processes[:10], 1):
                            command = process.get('command', 'N/A')
                            if len(command) > 50:
                                command = command[:47] + "..."
                            f.write(f"{rank:<4} {process.get('pid', 'N/A'):<8} {process.get('user', 'N/A'):<10} {process.get('cpu', 'N/A'):<6} {process.get('memory', 'N/A'):<6} {command}\n")
                
                f.write("\n" + "=" * 80 + "\n\n")
            
            f.write("Report generated by Ansible Lens - Web Interface\n")
            f.write(f"Export time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        return filename
