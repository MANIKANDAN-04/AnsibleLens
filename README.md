# 🔍 AnsibleLens - Universal Linux System Monitor

![AnsibleLens Logo](images/ansible-lens-logo.png)

**AnsibleLens** is a powerful, serverless system monitoring solution that provides comprehensive infrastructure monitoring through Ansible SSH connections. It offers both desktop GUI and web interface capabilities, making it the perfect 2-in-1 monitoring tool for Linux environments.

## 🌟 Key Features

### 🎯 **Dual Interface Support**
- **Desktop Application**: Native Tkinter-based GUI for local monitoring
- **Web Interface**: Browser-based dashboard accessible at `http://localhost:2424`
- **Identical Functionality**: Both interfaces provide the same features and data

### 📊 **Comprehensive Monitoring**
- **Filesystem Monitoring**: Real-time disk usage with customizable thresholds
- **System Updates Monitoring**: Track both regular updates and critical security patches across distributions
- **Process Monitoring**: Monitor top CPU and memory consuming processes with customizable thresholds
- **Multi-Host Management**: Monitor multiple servers from a single interface

### 🔧 **Advanced Features**
- **Serverless Architecture**: No agents required - uses existing SSH connections
- **Auto-Refresh**: Configurable automatic data refresh (10 seconds to 30 minutes)
- **Threshold Alerts**: Customizable critical and warning thresholds
- **Data Export**: CSV and comprehensive report generation
- **Cross-Platform**: Supports all major Linux distributions

## 📸 Screenshots

### Desktop Interface
![Desktop Interface - Filesystem Monitoring](images/desktop-filesystem.png)
*Desktop Interface showing filesystem monitoring with threshold-based color coding*

![Desktop Interface - Process Monitor](images/desktop-processes.png)
*Desktop Interface displaying top CPU and memory processes*

### Web Interface
![Web Interface - Dashboard](images/web-dashboard.png)
*Web Interface accessible at localhost:2424 with identical functionality*

![Web Interface - Package Updates](images/web-updates.png)
*Web Interface showing package update monitoring across multiple distributions*

## 🛠️ Installation

### 📦 Pre-built Packages (Recommended)

We provide ready-to-install packages for major Linux distributions and architectures:

#### **Ubuntu/Debian (AMD64)**
```bash
wget https://github.com/your-username/ansible-lens/releases/latest/download/ansible-lens_1.0.0_amd64.deb
sudo dpkg -i ansible-lens_1.0.0_amd64.deb
sudo apt-get install -f  # Fix dependencies if needed
```

#### **Ubuntu/Debian (ARM64)**
```bash
wget https://github.com/your-username/ansible-lens/releases/latest/download/ansible-lens_1.0.0_arm64.deb
sudo dpkg -i ansible-lens_1.0.0_arm64.deb
sudo apt-get install -f
```

#### **RHEL/Fedora/CentOS (AMD64)**
```bash
wget https://github.com/your-username/ansible-lens/releases/latest/download/ansible-lens-1.0.0-1.x86_64.rpm
sudo rpm -i ansible-lens-1.0.0-1.x86_64.rpm
# Or using dnf/yum
sudo dnf install ansible-lens-1.0.0-1.x86_64.rpm
```

#### **RHEL/Fedora/CentOS (ARM64)**
```bash
wget https://github.com/your-username/ansible-lens/releases/latest/download/ansible-lens-1.0.0-1.aarch64.rpm
sudo rpm -i ansible-lens-1.0.0-1.aarch64.rpm
```

### 📋 Prerequisites

**Required:**
- `ansible` (>= 6.0.0)
- `openssh-client`
- `python3` (for source installation)

**Auto-installed by packages:**
- `procps` - For process monitoring commands
- `coreutils` - For basic system utilities

### 🔧 Source Installation

```bash
# Clone the repository
git clone https://github.com/your-username/ansible-lens.git
cd ansible-lens/AnsibleLens

# Install Python dependencies
pip3 install -r requirements.txt

# Run directly
python3 main.py --desktop  # For desktop interface
python3 main.py --web      # For web interface
```

## 🚀 Quick Start

### 1. **Configure Ansible Inventory**

Create or update your Ansible inventory file (`/etc/ansible/hosts` or `~/.ansible/hosts`):

```ini
[monitoring]
server1 ansible_host=192.168.1.100 ansible_user=ubuntu
server2 ansible_host=192.168.1.101 ansible_user=centos
server3 ansible_host=192.168.1.102 ansible_user=admin

[databases]
db1 ansible_host=192.168.1.200 ansible_user=postgres
db2 ansible_host=192.168.1.201 ansible_user=mysql
```

### 2. **Test Ansible Connectivity**

```bash
# Test connectivity to all hosts
ansible all -m ping

# Test specific groups
ansible monitoring -m ping
ansible databases -m ping
```

### 3. **Launch AnsibleLens**

#### **Desktop Interface**
```bash
ansible-lens --desktop
# Or simply
ansible-lens
```

#### **Web Interface**
```bash
ansible-lens --web
# Access at http://localhost:2424
```

#### **Custom Web Configuration**
```bash
# Custom host and port
ansible-lens --web --host 0.0.0.0 --port 8080
# Access at http://your-ip:8080
```

## 💻 Supported Operating Systems

### 🏗️ **Architecture Support**
- ✅ **AMD64/x86_64** - Full support
- ✅ **ARM64/AArch64** - Full support

### 🐧 **Linux Distributions**

#### **Debian/Ubuntu Family**
- ✅ Ubuntu 18.04+ (LTS and regular releases)
- ✅ Debian 9+ (Stretch, Buster, Bullseye, Bookworm)

#### **Red Hat Family**
- ✅ RHEL 7, 8, 9
- ✅ CentOS 7, 8 (and CentOS Stream)
- ✅ Fedora 32+


## 🎛️ Interface Overview

### 🖥️ **Desktop Interface Features**

![Desktop Interface Layout](images/desktop-layout.png)

#### **Main Components:**
1. **Auto-Refresh Controls**: Enable/disable automatic refresh with configurable intervals
2. **Threshold Settings**: Set critical and warning levels for filesystem and process monitoring
3. **Multi-Tab Interface**:
   - 📁 **Filesystem Monitoring**: Overview and detailed filesystem usage
   - 📦 **System Updates**: Track all available updates and security patches
   - ⚙️ **Process Monitor**: Top CPU and memory consuming processes with thresholds
   - 📄 **Raw Output**: JSON data for debugging and analysis

#### **Key Features:**
- **Real-time Updates**: Configurable auto-refresh (10 seconds to 30 minutes)
- **Color-coded Status**: Green (Healthy), Yellow (Warning), Red (Critical)
- **Host Selection**: Dropdown menus for detailed host analysis
- **Export Functions**: CSV and comprehensive report generation

### 🌐 **Web Interface Features**

![Web Interface Layout](images/web-layout.png)

The web interface provides **identical functionality** to the desktop version with:

- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Real-time Updates**: Same auto-refresh capabilities as desktop
- **Identical UI**: Same layout, colors, and functionality
- **Network Access**: Share monitoring dashboard across your network

#### **Access URLs:**
- **Local Access**: `http://localhost:2424`
- **Network Access**: `http://your-server-ip:2424` (when using `--host 0.0.0.0`)

## ⚙️ Configuration & Usage

### 🔄 **Auto-Refresh Settings**

Both interfaces support configurable auto-refresh:

![Auto-Refresh Configuration](images/auto-refresh-config.png)

**Available Intervals:**
- 10 seconds
- 15 seconds  
- 30 seconds (default)
- 45 seconds
- 1 minute
- 2 minutes
- 5 minutes
- 10 minutes
- 15 minutes
- 30 minutes

### 📊 **Threshold Configuration**

#### **Filesystem Thresholds**
- **Critical**: Default 90% (customizable)
- **Warning**: Default 75% (customizable)

![Filesystem Thresholds](images/filesystem-thresholds.png)

#### **Process Thresholds**
- **CPU High**: Default 50% (customizable)
- **CPU Medium**: Default 20% (customizable)  
- **Memory High**: Default 10% (customizable)
- **Memory Medium**: Default 5% (customizable)

![Process Thresholds](images/process-thresholds.png)

### 📤 **Data Export**

#### **CSV Export**
Exports filesystem data in CSV format for analysis:
```csv
Host,Filesystem,Size,Used,Available,Use%,Mounted,Status
server1,/dev/sda1,20G,12G,8.2G,60%,/,HEALTHY
server1,/dev/sda2,50G,45G,5.1G,90%,/var,CRITICAL
```

#### **Comprehensive Reports**
Generates detailed text reports including:
- Summary statistics
- Host-by-host analysis
- Threshold violations
- Package update summaries

![Export Options](images/export-options.png)

## 🔧 Advanced Usage

### 🎯 **Command Line Options**

```bash
# Desktop interface (default)
ansible-lens --desktop

# Web interface with default settings
ansible-lens --web

# Web interface with custom host/port
ansible-lens --web --host 0.0.0.0 --port 8080

# Web interface with debug mode
ansible-lens --web --debug

# Show help
ansible-lens --help
```

### 🔌 **Service Mode**

AnsibleLens can run as a system service for continuous monitoring:

```bash
# Install as systemd service (included in packages)
sudo systemctl enable ansible-lens
sudo systemctl start ansible-lens

# Check service status
sudo systemctl status ansible-lens

# View logs
sudo journalctl -u ansible-lens -f
```

### 🌐 **Network Configuration**

For network access to the web interface:

```bash
# Allow external connections
ansible-lens --web --host 0.0.0.0 --port 2424

# With firewall configuration (Ubuntu/Debian)
sudo ufw allow 2424

# With firewall configuration (RHEL/CentOS)
sudo firewall-cmd --add-port=2424/tcp --permanent
sudo firewall-cmd --reload
```

### 📁 **Configuration Files**

The application stores configuration in:
- **Linux**: `~/.config/ansible-lens/`
- **Settings**: Auto-saved threshold and refresh preferences

## 🔍 Monitoring Features

### 📁 **Filesystem Monitoring**

![Filesystem Monitoring](images/filesystem-detailed.png)

**Capabilities:**
- Real-time disk usage monitoring
- Customizable warning and critical thresholds
- Color-coded status indicators
- Overview and detailed views
- Multi-host comparison

**Supported Filesystems:**
- ext2, ext3, ext4
- XFS, Btrfs
- ZFS (where available)
- tmpfs, devtmpfs
- Network filesystems (NFS, CIFS)

### 📦 **System Updates Monitoring**

![System Updates](images/system-updates.png)

**Comprehensive Update Tracking:**
- **All Available Updates**: Complete list of packages ready for update
- **Security Updates**: Critical security patches identified separately  
- **Distribution Auto-Detection**: Automatically detects and adapts to your Linux distribution
- **Update Count Summaries**: Quick overview of total and security updates per host

**Distribution Support:**
- **Debian/Ubuntu**: `apt` (regular and security updates detection)
- **RHEL/CentOS/Fedora**: `dnf`/`yum` (including security-specific updates)

**Key Features:**
- **Dual Update Categories**: Separate tracking of regular vs. security updates
- **Real-time Status**: Live update counts with color-coded indicators
- **Package Details**: Full package names and versions available for update
- **Security Priority**: Security updates highlighted with critical status indicators

### ⚙️ **Process Monitoring**

![Process Monitoring](images/process-monitor.png)

**Advanced CPU & Memory Monitoring:**
- **Top CPU Processes**: Real-time tracking of highest CPU consuming processes
- **Top Memory Processes**: Live monitoring of memory-intensive applications
- **Dual-View Display**: Side-by-side CPU and memory process tables
- **Configurable Thresholds**: Set custom warning levels for CPU and memory usage

**Threshold Configuration:**
- **CPU Monitoring**: High and medium threshold alerts (default: 50% and 20%)
- **Memory Monitoring**: High and medium threshold alerts (default: 10% and 5%)
- **Color-Coded Alerts**: Visual indicators for processes exceeding thresholds
- **Real-time Updates**: Live process information with configurable refresh intervals

**Displayed Information:**
- **Process Details**: User, PID, CPU%, Memory%, Command
- **Resource Usage**: Accurate CPU and memory percentage tracking
- **Command Information**: Full command details with truncation for readability
- **Cross-Platform**: Consistent process parsing across all supported distributions

## 🛠️ Building from Source

### 📦 **Build System**

The project includes a comprehensive Docker-based build system for creating packages:

```bash
cd ansible-lens-build

# Build all packages for all platforms
./scripts/build-all-docker.sh

# Packages will be generated in dist/ directory:
# - ansible-lens_1.0.0_amd64.deb
# - ansible-lens_1.0.0_arm64.deb  
# - ansible-lens-1.0.0-1.x86_64.rpm
# - ansible-lens-1.0.0-1.aarch64.rpm
```

### 🏗️ **Build Requirements**

- Docker with buildx support
- QEMU emulation (for cross-platform builds)
- 2GB+ available disk space

### 🎯 **Custom Builds**

```bash
# Build specific platform
cd docker/ubuntu-amd64
docker build -t ansible-lens-ubuntu .

# Build with custom version
export VERSION=1.1.0
./scripts/build-all-docker.sh
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### 🐛 **Reporting Issues**

When reporting issues, please include:
- Operating system and version
- AnsibleLens version
- Ansible version
- Error messages or screenshots
- Steps to reproduce

### 💡 **Feature Requests**

We're always looking to improve! Suggestions for:
- New monitoring metrics
- Additional distribution support
- UI enhancements
- Performance improvements

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Ansible Community**: For the powerful automation framework
- **Tkinter**: For the desktop GUI framework
- **Python Community**: For the excellent libraries and tools
- **Linux Distributions**: For consistent package management interfaces


## 🎯 Quick Reference

### **Installation Commands**
```bash
# Ubuntu/Debian
sudo dpkg -i ansible-lens_1.0.0_amd64.deb

# RHEL/Fedora  
sudo rpm -i ansible-lens-1.0.0-1.x86_64.rpm

# Source
python3 main.py --desktop
```

### **Launch Commands**
```bash
ansible-lens --desktop    # Desktop GUI
ansible-lens --web        # Web interface (localhost:2424)
ansible-lens --web --host 0.0.0.0  # Network accessible
```

### **Service Commands**
```bash
sudo systemctl enable ansible-lens   # Enable service
sudo systemctl start ansible-lens    # Start service
sudo systemctl status ansible-lens   # Check status
```

---

**AnsibleLens** - *Powerful, serverless infrastructure monitoring made simple* 🔍✨
