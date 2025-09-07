"""
Data Manager for Ansible System Monitor
Handles all data parsing and processing operations
"""

import subprocess
import os
from datetime import datetime
from typing import Dict, List, Any, Optional


class AnsibleDataManager:
    
    def __init__(self):
        self.hosts_data = {}
        self.updates_data = {}
        self.processes_data = {}
    
    def run_ansible_command(self) -> Optional[Dict[str, Any]]:
        try:
            print(f"DEBUG: Working in directory: {os.getcwd()}")
            
            env = os.environ.copy()
            env['LANG'] = 'en_US.UTF-8'
            env['LC_ALL'] = 'en_US.UTF-8'
            
            fs_cmd = ["ansible", "all", "-m", "shell", "-a", "df -h"]
            fs_result = subprocess.run(fs_cmd, capture_output=True, text=True, timeout=60, env=env)
            print("DEBUG: FS STDOUT:", fs_result.stdout[:500])
            print("DEBUG: FS STDERR:", fs_result.stderr)
            
            updates_cmd = ["ansible", "all", "-m", "shell", "-a", """
if [ -f /etc/os-release ]; then
    . /etc/os-release
    echo "DISTRO:$NAME ($VERSION_ID)"
elif [ -f /etc/redhat-release ]; then
    echo "DISTRO:$(cat /etc/redhat-release)"
elif [ -f /etc/debian_version ]; then
    echo "DISTRO:Debian $(cat /etc/debian_version)"
elif [ -f /etc/SuSE-release ]; then
    echo "DISTRO:SUSE $(head -1 /etc/SuSE-release)"
else
    echo "DISTRO:Unknown $(uname -s)"
fi

echo 'PACKAGES_START:'

if command -v apt >/dev/null 2>&1; then
    apt list --upgradable 2>/dev/null | tail -n +2 | head -100
elif command -v dnf >/dev/null 2>&1; then
    dnf check-update -q 2>/dev/null | grep -v "^$" | head -100 || true
elif command -v yum >/dev/null 2>&1; then
    yum check-update -q 2>/dev/null | grep -v "^$" | head -100 || true
elif command -v zypper >/dev/null 2>&1; then
    zypper list-updates 2>/dev/null | grep -v '^Repository' | grep -v '^-' | grep -v '^Loading' | head -100 || true
elif command -v apk >/dev/null 2>&1; then
    apk list --upgradable 2>/dev/null | head -100 || true
elif command -v pacman >/dev/null 2>&1; then
    pacman -Qu 2>/dev/null | head -100 || true
elif command -v emerge >/dev/null 2>&1; then
    emerge -uDNp --quiet @world 2>/dev/null | grep "^\\[" | head -100 || true
else
    echo 'No supported package manager found'
fi

echo 'PACKAGES_END:'
echo 'SECURITY_START:'

if command -v apt >/dev/null 2>&1; then
    apt list --upgradable 2>/dev/null | grep -i security | head -50 || true
elif command -v dnf >/dev/null 2>&1; then
    dnf --security check-update -q 2>/dev/null | grep -v "^$" | head -50 || true
elif command -v yum >/dev/null 2>&1; then
    yum --security check-update -q 2>/dev/null | grep -v "^$" | head -50 || true
elif command -v zypper >/dev/null 2>&1; then
    zypper list-updates --category security 2>/dev/null | grep -v '^Repository' | grep -v '^-' | head -50 || true
else
    echo 'Security updates detection not available for this distribution'
fi

echo 'SECURITY_END:'
echo 'TIMESTAMP:'
date '+%Y-%m-%d %H:%M:%S'
"""]
            
            updates_result = subprocess.run(updates_cmd, capture_output=True, text=True, timeout=120, env=env)
            print("DEBUG: Updates STDOUT:", updates_result.stdout[:500])
            print("DEBUG: Updates STDERR:", updates_result.stderr)
            
            processes_cmd = ["ansible", "all", "-m", "shell", "-a", """
echo 'CPU_PROCESSES_START:'
if ps aux >/dev/null 2>&1; then
    ps aux --sort=-%cpu 2>/dev/null | head -21 || ps aux | sort -k3 -nr | head -21
elif ps -eo pid,ppid,user,%cpu,%mem,vsz,rss,tty,stat,start,time,comm >/dev/null 2>&1; then
    ps -eo pid,ppid,user,%cpu,%mem,vsz,rss,tty,stat,start,time,comm --sort=-%cpu | head -21
else
    ps -ef | head -21
fi
echo 'CPU_PROCESSES_END:'

echo 'MEMORY_PROCESSES_START:'
if ps aux >/dev/null 2>&1; then
    ps aux --sort=-%mem 2>/dev/null | head -21 || ps aux | sort -k4 -nr | head -21
elif ps -eo pid,ppid,user,%cpu,%mem,vsz,rss,tty,stat,start,time,comm >/dev/null 2>&1; then
    ps -eo pid,ppid,user,%cpu,%mem,vsz,rss,tty,stat,start,time,comm --sort=-%mem | head -21
else
    ps -ef | head -21
fi
echo 'MEMORY_PROCESSES_END:'

echo 'TIMESTAMP:'
date '+%Y-%m-%d %H:%M:%S'
"""]
            
            processes_result = subprocess.run(processes_cmd, capture_output=True, text=True, timeout=60, env=env)
            print("DEBUG: Processes STDOUT:", processes_result.stdout[:500])
            print("DEBUG: Processes STDERR:", processes_result.stderr)
            
            parsed_data = {}
            
            if fs_result.returncode == 0:
                fs_data = self.parse_ansible_output(fs_result.stdout)
                print("DEBUG: Parsed hosts_data:", fs_data.get('hosts_data', {}))
                parsed_data.update(fs_data)
            else:
                print(f"Filesystem command failed: {fs_result.stderr}")
                return None
            
            if updates_result.returncode == 0:
                updates_data = self.parse_updates_output(updates_result.stdout)
                parsed_data['updates_data'] = updates_data
                parsed_data['updates_raw_output'] = updates_result.stdout
            else:
                print(f"Updates command failed: {updates_result.stderr}")
                parsed_data['updates_data'] = {}
                parsed_data['updates_raw_output'] = f"Updates check failed: {updates_result.stderr}"
            
            if processes_result.returncode == 0:
                processes_data = self.parse_processes_output(processes_result.stdout)
                parsed_data['processes_data'] = processes_data
                parsed_data['processes_raw_output'] = processes_result.stdout
            else:
                print(f"Processes command failed: {processes_result.stderr}")
                parsed_data['processes_data'] = {}
                parsed_data['processes_raw_output'] = f"Processes check failed: {processes_result.stderr}"
                
            return parsed_data
                
        except subprocess.TimeoutExpired:
            print("Ansible command timed out")
            return None
        except Exception as e:
            print(f"Error running ansible command: {e}")
            return None
    
    def parse_ansible_output(self, output: str) -> Dict[str, Any]:
        hosts_data = {}
        raw_output = output
        
        lines = output.split('\n')
        current_host = None
        collecting_df_output = False
        current_output = []
        
        for line in lines:
            if (' | CHANGED |' in line or ' | SUCCESS |' in line) and 'rc=0' in line:
                if current_host and current_output:
                    hosts_data[current_host] = self.parse_df_output('\n'.join(current_output))
                
                host_part = line.split(' |')[0].strip()
                current_host = host_part
                current_output = []
                collecting_df_output = True
                print(f"DEBUG: Found host: {current_host}")
                continue
            
            if collecting_df_output and current_host and line.strip():
                if (not line.strip().startswith('{') and 
                    'ansible_facts' not in line and 
                    'changed' not in line and 
                    'rc=' not in line and
                    'UNREACHABLE' not in line and
                    'FAILED' not in line):
                    current_output.append(line.strip())
        
        if current_host and current_output:
            hosts_data[current_host] = self.parse_df_output('\n'.join(current_output))
        
        print(f"DEBUG: Total hosts parsed: {len(hosts_data)}")
        return {'hosts_data': hosts_data, 'raw_output': raw_output}
    
    def parse_df_output(self, df_output: str) -> List[Dict[str, str]]:
        lines = df_output.strip().split('\n')
        filesystems = []
        
        for line in lines:
            if not line.strip() or line.startswith('Filesystem'):
                continue
            
            parts = line.split()
            if len(parts) >= 6:
                filesystem = parts[0]
                size = parts[1] if len(parts) > 1 else 'N/A'
                used = parts[2] if len(parts) > 2 else 'N/A'
                available = parts[3] if len(parts) > 3 else 'N/A'
                use_percent = parts[4] if len(parts) > 4 else 'N/A'
                mounted_on = ' '.join(parts[5:]) if len(parts) > 5 else (parts[5] if len(parts) == 6 else 'N/A')
                
                filesystem_data = {
                    'filesystem': filesystem,
                    'size': size,
                    'used': used,
                    'available': available,
                    'use_percent': use_percent,
                    'mounted_on': mounted_on
                }
                filesystems.append(filesystem_data)
        
        return filesystems
    
    def parse_updates_output(self, output: str) -> Dict[str, Dict[str, Any]]:
        updates_data = {}
        
        lines = output.split('\n')
        current_host = None
        collecting_updates_output = False
        current_output = []
        
        for line in lines:
            if ' | CHANGED | rc=0 >>' in line or ' | SUCCESS | rc=0 >>' in line:
                if current_host and current_output:
                    updates_data[current_host] = self.parse_single_host_updates('\n'.join(current_output))
                
                current_host = line.split(' |')[0].strip()
                current_output = []
                collecting_updates_output = True
                continue
            
            if collecting_updates_output and current_host and line.strip():
                if not line.strip().startswith('{') and 'ansible_facts' not in line and 'changed' not in line and 'rc=' not in line:
                    current_output.append(line.strip())
        
        if current_host and current_output:
            updates_data[current_host] = self.parse_single_host_updates('\n'.join(current_output))
        
        return updates_data
    
    def parse_single_host_updates(self, updates_output: str) -> Dict[str, Any]:
        lines = updates_output.strip().split('\n')
        
        distro = "Unknown"
        packages = []
        security_packages = []
        timestamp = "Unknown"
        
        current_section = None
        
        for line in lines:
            line = line.strip()
            
            if line.startswith('DISTRO:'):
                distro = line.replace('DISTRO:', '').strip()
            elif line == 'PACKAGES_START:':
                current_section = 'packages'
            elif line == 'PACKAGES_END:':
                current_section = None
            elif line == 'SECURITY_START:':
                current_section = 'security'
            elif line == 'SECURITY_END:':
                current_section = None
            elif line.startswith('TIMESTAMP:'):
                timestamp_part = line.replace('TIMESTAMP:', '').strip()
                if timestamp_part:
                    timestamp = timestamp_part
            elif line and current_section == 'packages':
                if self.is_valid_package_line(line, distro):
                    packages.append(line)
            elif line and current_section == 'security':
                if self.is_valid_package_line(line, distro):
                    security_packages.append(line)
            elif current_section is None and not any(marker in line for marker in ['DISTRO:', 'PACKAGES_', 'SECURITY_', 'TIMESTAMP:']):
                if timestamp == "Unknown" and self.is_timestamp_line(line):
                    timestamp = line
        
        if timestamp == "Unknown":
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        total_updates = len(packages)
        security_count = len(security_packages)
        
        if total_updates == 0:
            status = "🟢 Up to date"
        elif security_count > 0:
            status = f"🔴 {security_count} security"
        elif total_updates > 10:
            status = f"🟡 {total_updates} updates"
        else:
            status = f"🟡 {total_updates} updates"
        
        return {
            'distro': distro,
            'total_updates': total_updates,
            'security_updates': security_count,
            'status': status,
            'timestamp': timestamp if timestamp != "Unknown" else datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'packages': packages,
            'security_packages': security_packages
        }
    
    def is_valid_package_line(self, line: str, distro: str) -> bool:
        if not line or line.isspace():
            return False
        
        skip_patterns = [
            'WARNING', 'Last metadata', 'Loaded plugins', 'Loading repository',
            'Repository', 'Listing', '^-+$', '^=+$', 'No packages', 'marked for upgrade'
        ]
        
        for pattern in skip_patterns:
            if pattern in line:
                return False
        
        if 'Ubuntu' in distro or 'Debian' in distro:
            return '/' in line and 'upgradable' in line.lower()
        elif 'RHEL' in distro or 'CentOS' in distro or 'Fedora' in distro:
            return '.' in line and len(line.split()) >= 3
        elif 'SUSE' in distro or 'openSUSE' in distro:
            return '|' in line or (len(line.split()) >= 3 and not line.startswith('S'))
        elif 'Alpine' in distro:
            return 'available:' in line.lower()
        elif 'Arch' in distro:
            return '->' in line
        else:
            return len(line.split()) >= 2 and not line.startswith('#')
    
    def is_timestamp_line(self, line: str) -> bool:
        timestamp_indicators = [
            'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun',
            'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
            'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec',
            '202', '201'
        ]
        return any(indicator in line for indicator in timestamp_indicators)
    
    def determine_update_status(self, total_updates: int, security_count: int) -> str:
        if total_updates == 0:
            return "🟢 Up to date"
        elif security_count > 0:
            return f"🔴 {security_count} security"
        elif total_updates > 10:
            return f"🟡 {total_updates} updates"
        else:
            return f"🟡 {total_updates} updates"
    
    def parse_processes_output(self, output: str) -> Dict[str, Dict[str, Any]]:
        processes_data = {}
        
        lines = output.split('\n')
        current_host = None
        collecting_processes_output = False
        current_output = []
        
        for line in lines:
            if ' | CHANGED | rc=0 >>' in line or ' | SUCCESS | rc=0 >>' in line:
                if current_host and current_output:
                    processes_data[current_host] = self.parse_single_host_processes('\n'.join(current_output))
                
                current_host = line.split(' |')[0].strip()
                current_output = []
                collecting_processes_output = True
                continue
            
            if collecting_processes_output and current_host and line.strip():
                if not line.strip().startswith('{') and 'ansible_facts' not in line and 'changed' not in line and 'rc=' not in line:
                    current_output.append(line.strip())
        
        if current_host and current_output:
            processes_data[current_host] = self.parse_single_host_processes('\n'.join(current_output))
        
        return processes_data
    
    def parse_single_host_processes(self, processes_output: str) -> Dict[str, Any]:
        lines = processes_output.strip().split('\n')
        
        cpu_processes = []
        memory_processes = []
        timestamp = "Unknown"
        
        current_section = None
        
        for line in lines:
            line = line.strip()
            
            if line == 'CPU_PROCESSES_START:':
                current_section = 'cpu'
            elif line == 'CPU_PROCESSES_END:':
                current_section = None
            elif line == 'MEMORY_PROCESSES_START:':
                current_section = 'memory'
            elif line == 'MEMORY_PROCESSES_END:':
                current_section = None
            elif line.startswith('TIMESTAMP:'):
                timestamp_part = line.replace('TIMESTAMP:', '').strip()
                if timestamp_part:
                    timestamp = timestamp_part
            elif line and current_section == 'cpu':
                if not line.startswith('USER') and line and len(line.split()) >= 11:
                    cpu_processes.append(self.parse_process_line(line))
            elif line and current_section == 'memory':
                if not line.startswith('USER') and line and len(line.split()) >= 11:
                    memory_processes.append(self.parse_process_line(line))
            elif current_section is None and not any(marker in line for marker in ['CPU_PROCESSES_', 'MEMORY_PROCESSES_', 'TIMESTAMP:']):
                if timestamp == "Unknown" and any(month in line for month in ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']):
                    timestamp = line
        
        if timestamp == "Unknown":
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        return {
            'cpu_processes': cpu_processes[:20],
            'memory_processes': memory_processes[:20],
            'timestamp': timestamp
        }
    
    def parse_process_line(self, line: str) -> Dict[str, str]:
        parts = line.split(None, 10)
        
        if len(parts) >= 11:
            return {
                'user': parts[0],
                'pid': parts[1],
                'cpu': parts[2],
                'memory': parts[3],
                'vsz': parts[4],
                'rss': parts[5],
                'tty': parts[6],
                'stat': parts[7],
                'start': parts[8],
                'time': parts[9],
                'command': parts[10] if len(parts) > 10 else ''
            }
        else:
            return {
                'user': parts[0] if len(parts) > 0 else 'N/A',
                'pid': parts[1] if len(parts) > 1 else 'N/A',
                'cpu': parts[2] if len(parts) > 2 else '0.0',
                'memory': parts[3] if len(parts) > 3 else '0.0',
                'vsz': parts[4] if len(parts) > 4 else 'N/A',
                'rss': parts[5] if len(parts) > 5 else 'N/A',
                'tty': parts[6] if len(parts) > 6 else 'N/A',
                'stat': parts[7] if len(parts) > 7 else 'N/A',
                'start': parts[8] if len(parts) > 8 else 'N/A',
                'time': parts[9] if len(parts) > 9 else 'N/A',
                'command': ' '.join(parts[10:]) if len(parts) > 10 else 'N/A'
            }
