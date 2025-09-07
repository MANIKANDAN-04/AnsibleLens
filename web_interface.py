#!/usr/bin/env python3
"""
Enhanced Web Interface for Ansible Lens
Exact replica of the desktop Tkinter UI with all features
"""

import http.server
import socketserver
import json
import urllib.parse
import threading
import time
import os
import sys
import tempfile
from datetime import datetime


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.data_manager import AnsibleDataManager


class AnsibleEnhancedWebServer:
    def __init__(self, host='localhost', port=2424):
        self.host = host
        self.port = port
        self.data_manager = AnsibleDataManager()
        
        
        self.hosts_data = {}
        self.updates_data = {}
        self.processes_data = {}
        self.last_updated = None
        self.is_refreshing = False
        
        
        self.critical_threshold = 90
        self.warning_threshold = 75
        self.cpu_high_threshold = 50
        self.cpu_medium_threshold = 20
        self.memory_high_threshold = 10
        self.memory_medium_threshold = 5
        self.auto_refresh_enabled = True
        self.refresh_interval = 30
    
    def create_handler(self):
        server_instance = self
        
        class AnsibleWebHandler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
            
            def do_GET(self):
                if self.path == '/':
                    self.serve_main_page()
                elif self.path == '/api/data':
                    self.serve_data()
                elif self.path.startswith('/api/export/'):
                    self.handle_export()
                else:
                    self.send_error(404)
            
            def do_POST(self):
                if self.path == '/api/refresh':
                    self.handle_refresh()
                elif self.path == '/api/settings':
                    self.handle_settings()
                else:
                    self.send_error(404)
            
            def serve_main_page(self):
                html_content = self.get_enhanced_html()
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(html_content.encode())
            
            def serve_data(self):
                data = {
                    'hosts_data': server_instance.hosts_data,
                    'updates_data': server_instance.updates_data,
                    'processes_data': server_instance.processes_data,
                    'last_updated': server_instance.last_updated,
                    'settings': {
                        'critical_threshold': server_instance.critical_threshold,
                        'warning_threshold': server_instance.warning_threshold,
                        'cpu_high_threshold': server_instance.cpu_high_threshold,
                        'cpu_medium_threshold': server_instance.cpu_medium_threshold,
                        'memory_high_threshold': server_instance.memory_high_threshold,
                        'memory_medium_threshold': server_instance.memory_medium_threshold,
                        'auto_refresh_enabled': server_instance.auto_refresh_enabled,
                        'refresh_interval': server_instance.refresh_interval
                    }
                }
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(data).encode())
            
            def handle_refresh(self):
                if not server_instance.is_refreshing:
                    threading.Thread(target=server_instance.refresh_data_background, daemon=True).start()
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'refreshing'}).encode())
            
            def handle_settings(self):
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                try:
                    settings = json.loads(post_data.decode('utf-8'))
                    
                    
                    if 'critical_threshold' in settings:
                        server_instance.critical_threshold = int(settings['critical_threshold'])
                    if 'warning_threshold' in settings:
                        server_instance.warning_threshold = int(settings['warning_threshold'])
                    if 'cpu_high_threshold' in settings:
                        server_instance.cpu_high_threshold = int(settings['cpu_high_threshold'])
                    if 'cpu_medium_threshold' in settings:
                        server_instance.cpu_medium_threshold = int(settings['cpu_medium_threshold'])
                    if 'memory_high_threshold' in settings:
                        server_instance.memory_high_threshold = int(settings['memory_high_threshold'])
                    if 'memory_medium_threshold' in settings:
                        server_instance.memory_medium_threshold = int(settings['memory_medium_threshold'])
                    if 'auto_refresh_enabled' in settings:
                        server_instance.auto_refresh_enabled = bool(settings['auto_refresh_enabled'])
                    if 'refresh_interval' in settings:
                        server_instance.refresh_interval = int(settings['refresh_interval'])
                    
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({'status': 'success'}).encode())
                except Exception as e:
                    self.send_error(400, str(e))
            
            def handle_export(self):
                try:
                    if 'csv' in self.path:
                        csv_content = server_instance.generate_csv()
                        
                        self.send_response(200)
                        self.send_header('Content-type', 'text/csv')
                        self.send_header('Content-Disposition', 'attachment; filename="ansible_data.csv"')
                        self.end_headers()
                        self.wfile.write(csv_content.encode())
                    elif 'report' in self.path:
                        report_content = server_instance.generate_report()
                        
                        self.send_response(200)
                        self.send_header('Content-type', 'text/plain')
                        self.send_header('Content-Disposition', 'attachment; filename="ansible_report.txt"')
                        self.end_headers()
                        self.wfile.write(report_content.encode())
                except Exception as e:
                    self.send_error(500, str(e))
            
            def get_enhanced_html(self):
                return '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ansible System Monitor - Universal Linux Edition</title>
    <style>
        /* Tkinter-inspired styling */
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            margin: 0; 
            padding: 10px; 
            background: #f0f0f0; 
            color: #333;
        }
        .main-container { 
            max-width: 1500px; 
            margin: 0 auto; 
            background: #ffffff; 
            border: 1px solid #cccccc; 
            border-radius: 4px;
        }
        
        /* Header exactly like Tkinter */
        .header { 
            text-align: center; 
            padding: 10px; 
            background: #f8f8f8; 
            border-bottom: 1px solid #cccccc;
            font-size: 16px; 
            font-weight: bold; 
        }
        
        /* Control panel matching desktop layout */
        .controls-frame { 
            padding: 10px; 
            background: #f8f8f8; 
            border-bottom: 1px solid #cccccc; 
            display: flex; 
            justify-content: space-between; 
            align-items: center; 
        }
        
        .control-group { 
            display: flex; 
            align-items: center; 
            gap: 10px; 
        }
        
        /* Tkinter-style buttons */
        .tk-button { 
            background: #e1e1e1; 
            border: 2px outset #e1e1e1; 
            padding: 4px 12px; 
            font-size: 11px; 
            cursor: pointer; 
            color: #000;
        }
        .tk-button:hover { 
            background: #d4d4d4; 
        }
        .tk-button:active { 
            border: 2px inset #e1e1e1; 
        }
        
        /* Status label like Tkinter */
        .status-label { 
            padding: 2px 8px; 
            border: 1px inset #f0f0f0; 
            background: #f0f0f0; 
            font-size: 11px; 
        }
        
        /* Notebook tabs exactly like Tkinter */
        .notebook-tabs { 
            display: flex; 
            background: #f0f0f0; 
            border-bottom: 1px solid #cccccc; 
        }
        .notebook-tab { 
            background: #e1e1e1; 
            border: 1px solid #cccccc; 
            border-bottom: none; 
            padding: 6px 16px; 
            cursor: pointer; 
            font-size: 11px; 
            border-radius: 4px 4px 0 0; 
            margin-right: 2px;
        }
        .notebook-tab.active { 
            background: #ffffff; 
            border-bottom: 1px solid #ffffff; 
            position: relative; 
            z-index: 1; 
        }
        .notebook-tab:hover:not(.active) { 
            background: #d4d4d4; 
        }
        
        .tab-content { 
            display: none; 
            padding: 10px; 
        }
        .tab-content.active { 
            display: block; 
        }
        
        /* Threshold settings frame exactly like desktop */
        .threshold-frame { 
            border: 1px solid #cccccc; 
            margin-bottom: 10px; 
            background: #f8f8f8; 
        }
        .threshold-header { 
            background: #e1e1e1; 
            padding: 4px 8px; 
            border-bottom: 1px solid #cccccc; 
            font-size: 11px; 
            font-weight: bold; 
        }
        .threshold-content { 
            padding: 8px; 
            display: flex; 
            align-items: center; 
            gap: 10px; 
        }
        
        /* Input fields like Tkinter */
        .tk-entry { 
            border: 2px inset #f0f0f0; 
            padding: 2px 4px; 
            font-size: 11px; 
            width: 60px; 
        }
        .tk-label { 
            font-size: 11px; 
        }
        
        /* Sub-tabs (pills) like desktop */
        .sub-tabs { 
            display: flex; 
            margin-bottom: 10px; 
            gap: 2px; 
        }
        .sub-tab { 
            background: #e1e1e1; 
            border: 1px solid #cccccc; 
            padding: 4px 12px; 
            cursor: pointer; 
            font-size: 11px; 
            border-radius: 12px; 
        }
        .sub-tab.active { 
            background: #28a745; 
            color: white; 
            border-color: #28a745; 
        }
        .sub-tab:hover:not(.active) { 
            background: #d4d4d4; 
        }
        
        /* Tables exactly like Tkinter TreeView */
        .treeview { 
            border: 2px inset #f0f0f0; 
            background: white; 
            width: 100%; 
            font-size: 11px; 
        }
        .treeview th { 
            background: #e1e1e1; 
            border: 1px solid #cccccc; 
            padding: 4px 8px; 
            text-align: left; 
            font-weight: normal; 
            font-size: 11px; 
        }
        .treeview td { 
            border: 1px solid #e0e0e0; 
            padding: 2px 8px; 
            font-size: 11px; 
        }
        .treeview tr:hover { 
            background: #e6f3ff; 
        }
        
        /* Status colors exactly like desktop */
        .row-critical { 
            background-color: #ffcccc !important; 
        }
        .row-warning { 
            background-color: #ffffcc !important; 
        }
        .row-healthy { 
            background-color: #ccffcc !important; 
        }
        
        /* Summary labels like desktop */
        .summary-label { 
            padding: 8px; 
            margin-bottom: 10px; 
            border: 1px solid #cccccc; 
            background: #e6f3ff; 
            font-size: 11px; 
        }
        
        /* Host selector like desktop */
        .host-selector { 
            display: flex; 
            align-items: center; 
            gap: 8px; 
            margin-bottom: 10px; 
        }
        .tk-combobox { 
            border: 2px inset #f0f0f0; 
            padding: 2px 4px; 
            font-size: 11px; 
            width: 200px; 
        }
        
        /* Loading indicator */
        .loading { 
            text-align: center; 
            padding: 20px; 
            font-size: 11px; 
        }
        
        /* Auto-refresh controls like desktop */
        .auto-refresh-frame { 
            border: 1px solid #cccccc; 
            background: #f8f8f8; 
            padding: 4px 8px; 
            font-size: 11px; 
        }
        .auto-refresh-frame input[type="checkbox"] { 
            margin-right: 4px; 
        }
        
        /* Export buttons group */
        .export-frame { 
            border: 1px solid #cccccc; 
            background: #f8f8f8; 
            padding: 4px 8px; 
            font-size: 11px; 
        }
        
        /* Responsive adjustments */
        @media (max-width: 1200px) {
            .controls-frame { 
                flex-direction: column; 
                gap: 10px; 
            }
            .control-group { 
                flex-wrap: wrap; 
            }
        }
    </style>
</head>
<body>
    <div class="main-container">
        <!-- Header exactly like desktop -->
        <div class="header">
            Ansible System Monitor - Universal Linux Edition
        </div>
        
        <!-- Controls exactly like desktop layout -->
        <div class="controls-frame">
            <div class="control-group">
                <button id="refreshBtn" class="tk-button" onclick="refreshData()">Refresh Now</button>
                
                <div class="auto-refresh-frame">
                    <input type="checkbox" id="autoRefreshCheck" checked onchange="toggleAutoRefresh()">
                    <label for="autoRefreshCheck">Enable</label>
                    <label>Every:</label>
                    <select id="intervalSelect" class="tk-combobox" onchange="updateInterval()">
                        <option value="10">10 seconds</option>
                        <option value="15">15 seconds</option>
                        <option value="30" selected>30 seconds</option>
                        <option value="45">45 seconds</option>
                        <option value="60">1 minute</option>
                        <option value="120">2 minutes</option>
                        <option value="300">5 minutes</option>
                        <option value="600">10 minutes</option>
                        <option value="900">15 minutes</option>
                        <option value="1800">30 minutes</option>
                    </select>
                </div>
                
                <span id="statusLabel" class="status-label">Ready</span>
            </div>
            
            <div class="control-group">
                <div class="export-frame">
                    <button class="tk-button" onclick="exportData('csv')">Export CSV</button>
                    <button class="tk-button" onclick="exportData('report')">Export Report</button>
                </div>
                <span id="lastUpdatedLabel" class="tk-label"></span>
            </div>
        </div>
        
        <div id="loadingIndicator" class="loading" style="display: none;">Refreshing...</div>
        
        <!-- Main Notebook exactly like desktop -->
        <div class="notebook-tabs">
            <div class="notebook-tab active" onclick="showMainTab('filesystem')">📁 Filesystem Monitoring</div>
            <div class="notebook-tab" onclick="showMainTab('updates')">📦 Package Updates</div>
            <div class="notebook-tab" onclick="showMainTab('processes')">⚙️ Process Monitor</div>
            <div class="notebook-tab" onclick="showMainTab('raw')">📄 Raw Output</div>
        </div>
        
        <!-- Filesystem Tab exactly like desktop -->
        <div id="filesystem" class="tab-content active">
            <!-- Threshold Settings exactly like desktop -->
            <div class="threshold-frame">
                <div class="threshold-header">Filesystem Threshold Settings</div>
                <div class="threshold-content">
                    <label class="tk-label">Critical (%):</label>
                    <input type="number" id="criticalThreshold" class="tk-entry" value="90" min="1" max="100">
                    
                    <label class="tk-label">Warning (%):</label>
                    <input type="number" id="warningThreshold" class="tk-entry" value="75" min="1" max="100">
                    
                    <button class="tk-button" onclick="applyThresholds()">Apply Thresholds</button>
                </div>
            </div>
            
            <!-- Sub-tabs exactly like desktop -->
            <div class="sub-tabs">
                <div class="sub-tab active" onclick="showSubTab('fs-overview')">Overview</div>
                <div class="sub-tab" onclick="showSubTab('fs-details')">Detailed View</div>
            </div>
            
            <!-- Overview subtab -->
            <div id="fs-overview" class="tab-content active">
                <div id="filesystemSummary" class="summary-label">Summary: Loading...</div>
                <table class="treeview">
                    <thead>
                        <tr>
                            <th>Host</th>
                            <th>Filesystem</th>
                            <th>Size</th>
                            <th>Used</th>
                            <th>Available</th>
                            <th>Use%</th>
                            <th>Mounted</th>
                        </tr>
                    </thead>
                    <tbody id="filesystemOverviewBody"></tbody>
                </table>
            </div>
            
            <!-- Detailed View subtab -->
            <div id="fs-details" class="tab-content">
                <div class="host-selector">
                    <label class="tk-label">Select Host:</label>
                    <select id="hostSelect" class="tk-combobox" onchange="onHostSelected()">
                        <option value="">Select a host...</option>
                    </select>
                </div>
                <div id="hostSummary" class="summary-label">Host Summary</div>
                <table class="treeview">
                    <thead>
                        <tr>
                            <th>Filesystem</th>
                            <th>Size</th>
                            <th>Used</th>
                            <th>Available</th>
                            <th>Use%</th>
                            <th>Mounted</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody id="filesystemDetailsBody"></tbody>
                </table>
            </div>
        </div>
        
        <!-- Updates Tab exactly like desktop -->
        <div id="updates" class="tab-content">
            <div class="host-selector">
                <label class="tk-label">Select Host:</label>
                <select id="updatesHostSelect" class="tk-combobox" onchange="onUpdatesHostSelected()">
                    <option value="">Select a host...</option>
                </select>
                <button class="tk-button" onclick="refreshUpdates()">Refresh Updates</button>
            </div>
            
            <div id="updatesSummary" class="summary-label">Select a host to view updates</div>
            
            <table class="treeview">
                <thead>
                    <tr>
                        <th>Host</th>
                        <th>Distribution</th>
                        <th>Total Updates</th>
                        <th>Security Updates</th>
                        <th>Status</th>
                        <th>Last Check</th>
                    </tr>
                </thead>
                <tbody id="updatesOverviewBody"></tbody>
            </table>
            
            <div id="packageDetails" style="display: none; margin-top: 10px;">
                <div style="display: flex; gap: 10px;">
                    <div style="flex: 1;">
                        <div class="threshold-header">Regular Updates</div>
                        <textarea id="regularUpdatesText" style="width: 100%; height: 200px; font-family: monospace; font-size: 10px;" readonly></textarea>
                    </div>
                    <div style="flex: 1;">
                        <div class="threshold-header">Security Updates</div>
                        <textarea id="securityUpdatesText" style="width: 100%; height: 200px; font-family: monospace; font-size: 10px;" readonly></textarea>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Processes Tab exactly like desktop -->
        <div id="processes" class="tab-content">
            <!-- Process Threshold Settings -->
            <div class="threshold-frame">
                <div class="threshold-header">Process Threshold Settings</div>
                <div class="threshold-content">
                    <label class="tk-label">CPU High (%):</label>
                    <input type="number" id="cpuHighThreshold" class="tk-entry" value="50" min="1" max="100">
                    
                    <label class="tk-label">CPU Medium (%):</label>
                    <input type="number" id="cpuMediumThreshold" class="tk-entry" value="20" min="1" max="100">
                    
                    <label class="tk-label">Memory High (%):</label>
                    <input type="number" id="memoryHighThreshold" class="tk-entry" value="10" min="1" max="100">
                    
                    <label class="tk-label">Memory Medium (%):</label>
                    <input type="number" id="memoryMediumThreshold" class="tk-entry" value="5" min="1" max="100">
                    
                    <button class="tk-button" onclick="applyProcessThresholds()">Apply</button>
                </div>
            </div>
            
            <div class="host-selector">
                <label class="tk-label">Select Host:</label>
                <select id="processesHostSelect" class="tk-combobox" onchange="onProcessesHostSelected()">
                    <option value="">Select a host...</option>
                </select>
                <button class="tk-button" onclick="refreshProcesses()">Refresh Processes</button>
            </div>
            
            <div id="processesSummary" class="summary-label">Select a host to view processes</div>
            
            <div style="display: flex; gap: 10px;">
                <div style="flex: 1;">
                    <div class="threshold-header">Top CPU Processes</div>
                    <table class="treeview">
                        <thead>
                            <tr>
                                <th>User</th>
                                <th>PID</th>
                                <th>CPU%</th>
                                <th>Memory%</th>
                                <th>Command</th>
                            </tr>
                        </thead>
                        <tbody id="cpuProcessesBody"></tbody>
                    </table>
                </div>
                <div style="flex: 1;">
                    <div class="threshold-header">Top Memory Processes</div>
                    <table class="treeview">
                        <thead>
                            <tr>
                                <th>User</th>
                                <th>PID</th>
                                <th>CPU%</th>
                                <th>Memory%</th>
                                <th>Command</th>
                            </tr>
                        </thead>
                        <tbody id="memoryProcessesBody"></tbody>
                    </table>
                </div>
            </div>
        </div>
        
        <!-- Raw Output Tab exactly like desktop -->
        <div id="raw" class="tab-content">
            <div class="sub-tabs">
                <div class="sub-tab active" onclick="showSubTab('raw-filesystem')">Filesystem Output</div>
                <div class="sub-tab" onclick="showSubTab('raw-updates')">Updates Output</div>
                <div class="sub-tab" onclick="showSubTab('raw-processes')">Processes Output</div>
            </div>
            
            <div id="raw-filesystem" class="tab-content active">
                <textarea id="rawFilesystemData" style="width: 100%; height: 400px; font-family: monospace; font-size: 10px;" readonly></textarea>
            </div>
            <div id="raw-updates" class="tab-content">
                <textarea id="rawUpdatesData" style="width: 100%; height: 400px; font-family: monospace; font-size: 10px;" readonly></textarea>
            </div>
            <div id="raw-processes" class="tab-content">
                <textarea id="rawProcessesData" style="width: 100%; height: 400px; font-family: monospace; font-size: 10px;" readonly></textarea>
            </div>
        </div>
    </div>

    <script>
        let autoRefreshInterval;
        let currentData = {};
        let currentSettings = {
            critical_threshold: 90,
            warning_threshold: 75,
            cpu_high_threshold: 50,
            cpu_medium_threshold: 20,
            memory_high_threshold: 10,
            memory_medium_threshold: 5,
            auto_refresh_enabled: true,
            refresh_interval: 30
        };
        
        // Initialize on page load
        document.addEventListener('DOMContentLoaded', function() {
            refreshData();
            toggleAutoRefresh();
        });
        
        // Tab management exactly like desktop
        function showMainTab(tabName) {
            document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
            document.querySelectorAll('.notebook-tab').forEach(tab => tab.classList.remove('active'));
            
            document.getElementById(tabName).classList.add('active');
            event.target.classList.add('active');
        }
        
        function showSubTab(tabName) {
            const parent = event.target.closest('.tab-content');
            parent.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
            parent.querySelectorAll('.sub-tab').forEach(tab => tab.classList.remove('active'));
            
            document.getElementById(tabName).classList.add('active');
            event.target.classList.add('active');
        }
        
        // Data refresh exactly like desktop
        function refreshData() {
            showLoading(true);
            updateStatus('Refreshing...');
            
            fetch('/api/refresh', { method: 'POST' })
                .then(() => {
                    setTimeout(() => {
                        fetch('/api/data')
                            .then(response => response.json())
                            .then(data => {
                                currentData = data;
                                if (data.settings) {
                                    currentSettings = data.settings;
                                    updateSettingsUI();
                                }
                                updateAllUI(data);
                                updateStatus('Ready');
                                showLoading(false);
                            })
                            .catch(error => {
                                console.error('Error:', error);
                                updateStatus('Error');
                                showLoading(false);
                            });
                    }, 3000);
                })
                .catch(error => {
                    console.error('Error:', error);
                    updateStatus('Error');
                    showLoading(false);
                });
        }
        
        // UI update functions exactly matching desktop behavior
        function updateAllUI(data) {
            updateFilesystemOverview(data.hosts_data || {});
            updateUpdatesOverview(data.updates_data || {});
            updateHostSelectors(data.hosts_data || {}, data.updates_data || {}, data.processes_data || {});
            updateRawData(data);
            
            if (data.last_updated) {
                document.getElementById('lastUpdatedLabel').textContent = 'Last updated: ' + data.last_updated;
            }
            
            // Update detailed views if hosts are selected
            onHostSelected();
            onUpdatesHostSelected();
            onProcessesHostSelected();
        }
        
        function updateFilesystemOverview(hostsData) {
            const tbody = document.getElementById('filesystemOverviewBody');
            tbody.innerHTML = '';
            
            let totalHosts = 0;
            let criticalCount = 0;
            let warningCount = 0;
            
            Object.entries(hostsData).forEach(([host, filesystems]) => {
                totalHosts++;
                let hostHasCritical = false;
                let hostHasWarning = false;
                
                filesystems.forEach(fs => {
                    const row = tbody.insertRow();
                    const usePercent = parseInt(fs.use_percent.replace('%', '')) || 0;
                    
                    let rowClass = 'row-healthy';
                    if (usePercent >= currentSettings.critical_threshold) {
                        rowClass = 'row-critical';
                        hostHasCritical = true;
                    } else if (usePercent >= currentSettings.warning_threshold) {
                        rowClass = 'row-warning';
                        hostHasWarning = true;
                    }
                    
                    row.className = rowClass;
                    row.innerHTML = 
                        '<td>' + host + '</td>' +
                        '<td>' + fs.filesystem + '</td>' +
                        '<td>' + fs.size + '</td>' +
                        '<td>' + fs.used + '</td>' +
                        '<td>' + fs.available + '</td>' +
                        '<td>' + fs.use_percent + '</td>' +
                        '<td>' + fs.mounted_on + '</td>';
                });
                
                if (hostHasCritical) criticalCount++;
                else if (hostHasWarning) warningCount++;
            });
            
            const summary = 'Summary: ' + totalHosts + ' hosts monitored - ' + criticalCount + ' critical, ' + warningCount + ' warnings';
            document.getElementById('filesystemSummary').textContent = summary;
        }
        
        function updateUpdatesOverview(updatesData) {
            const tbody = document.getElementById('updatesOverviewBody');
            tbody.innerHTML = '';
            
            Object.entries(updatesData).forEach(([host, updateInfo]) => {
                const row = tbody.insertRow();
                
                let rowClass = 'row-healthy';
                if (updateInfo.security_updates > 0) {
                    rowClass = 'row-critical';
                } else if (updateInfo.total_updates > 0) {
                    rowClass = 'row-warning';
                }
                
                row.className = rowClass;
                row.innerHTML = 
                    '<td>' + host + '</td>' +
                    '<td>' + (updateInfo.distro || 'Unknown') + '</td>' +
                    '<td>' + (updateInfo.total_updates || 0) + '</td>' +
                    '<td>' + (updateInfo.security_updates || 0) + '</td>' +
                    '<td>' + (updateInfo.status || 'Unknown') + '</td>' +
                    '<td>' + (updateInfo.timestamp || 'Unknown') + '</td>';
            });
        }
        
        function updateHostSelectors(hostsData, updatesData, processesData) {
            const hosts = Object.keys(hostsData);
            const updateSelectors = ['hostSelect', 'updatesHostSelect', 'processesHostSelect'];
            
            updateSelectors.forEach(selectorId => {
                const select = document.getElementById(selectorId);
                const currentValue = select.value;
                
                select.innerHTML = '<option value="">Select a host...</option>';
                hosts.forEach(host => {
                    const option = document.createElement('option');
                    option.value = host;
                    option.textContent = host;
                    select.appendChild(option);
                });
                
                if (hosts.includes(currentValue)) {
                    select.value = currentValue;
                }
            });
        }
        
        // Host selection handlers exactly like desktop
        function onHostSelected() {
            const hostName = document.getElementById('hostSelect').value;
            if (!hostName || !currentData.hosts_data[hostName]) {
                document.getElementById('hostSummary').textContent = 'Select a host to view details';
                document.getElementById('filesystemDetailsBody').innerHTML = '';
                return;
            }
            
            const filesystems = currentData.hosts_data[hostName];
            const tbody = document.getElementById('filesystemDetailsBody');
            tbody.innerHTML = '';
            
            let criticalCount = 0;
            let warningCount = 0;
            
            filesystems.forEach(fs => {
                const row = tbody.insertRow();
                const usePercent = parseInt(fs.use_percent.replace('%', '')) || 0;
                
                let status = 'Healthy';
                let rowClass = 'row-healthy';
                
                if (usePercent >= currentSettings.critical_threshold) {
                    status = 'Critical';
                    rowClass = 'row-critical';
                    criticalCount++;
                } else if (usePercent >= currentSettings.warning_threshold) {
                    status = 'Warning';
                    rowClass = 'row-warning';
                    warningCount++;
                }
                
                row.className = rowClass;
                row.innerHTML = 
                    '<td>' + fs.filesystem + '</td>' +
                    '<td>' + fs.size + '</td>' +
                    '<td>' + fs.used + '</td>' +
                    '<td>' + fs.available + '</td>' +
                    '<td>' + fs.use_percent + '</td>' +
                    '<td>' + fs.mounted_on + '</td>' +
                    '<td>' + status + '</td>';
            });
            
            const summary = 'Host: ' + hostName + ' - ' + filesystems.length + ' filesystems (' + criticalCount + ' critical, ' + warningCount + ' warnings)';
            document.getElementById('hostSummary').textContent = summary;
        }
        
        function onUpdatesHostSelected() {
            const hostName = document.getElementById('updatesHostSelect').value;
            if (!hostName || !currentData.updates_data[hostName]) {
                document.getElementById('updatesSummary').textContent = 'Select a host to view updates';
                document.getElementById('packageDetails').style.display = 'none';
                return;
            }
            
            const updateInfo = currentData.updates_data[hostName];
            
            const summary = hostName + ' (' + updateInfo.distro + ') - ' + updateInfo.total_updates + ' total updates, ' + updateInfo.security_updates + ' security updates';
            document.getElementById('updatesSummary').textContent = summary;
            
            document.getElementById('packageDetails').style.display = 'block';
            document.getElementById('regularUpdatesText').value = (updateInfo.packages || []).join('\\n') || 'No regular updates available';
            document.getElementById('securityUpdatesText').value = (updateInfo.security_packages || []).join('\\n') || 'No security updates available';
        }
        
        function onProcessesHostSelected() {
            const hostName = document.getElementById('processesHostSelect').value;
            if (!hostName || !currentData.processes_data[hostName]) {
                document.getElementById('processesSummary').textContent = 'Select a host to view processes';
                document.getElementById('cpuProcessesBody').innerHTML = '';
                document.getElementById('memoryProcessesBody').innerHTML = '';
                return;
            }
            
            const processInfo = currentData.processes_data[hostName];
            
            const summary = hostName + ' - Process data updated: ' + (processInfo.timestamp || 'Unknown');
            document.getElementById('processesSummary').textContent = summary;
            
            // Update CPU processes
            const cpuTbody = document.getElementById('cpuProcessesBody');
            cpuTbody.innerHTML = '';
            (processInfo.cpu_processes || []).forEach(proc => {
                const row = cpuTbody.insertRow();
                const cpuPercent = parseFloat(proc.cpu) || 0;
                
                let rowClass = '';
                if (cpuPercent >= currentSettings.cpu_high_threshold) {
                    rowClass = 'row-critical';
                } else if (cpuPercent >= currentSettings.cpu_medium_threshold) {
                    rowClass = 'row-warning';
                }
                
                row.className = rowClass;
                row.innerHTML = 
                    '<td>' + proc.user + '</td>' +
                    '<td>' + proc.pid + '</td>' +
                    '<td>' + proc.cpu + '%</td>' +
                    '<td>' + proc.memory + '%</td>' +
                    '<td title="' + proc.command + '">' + (proc.command.length > 30 ? proc.command.substring(0, 30) + '...' : proc.command) + '</td>';
            });
            
            // Update Memory processes
            const memTbody = document.getElementById('memoryProcessesBody');
            memTbody.innerHTML = '';
            (processInfo.memory_processes || []).forEach(proc => {
                const row = memTbody.insertRow();
                const memPercent = parseFloat(proc.memory) || 0;
                
                let rowClass = '';
                if (memPercent >= currentSettings.memory_high_threshold) {
                    rowClass = 'row-critical';
                } else if (memPercent >= currentSettings.memory_medium_threshold) {
                    rowClass = 'row-warning';
                }
                
                row.className = rowClass;
                row.innerHTML = 
                    '<td>' + proc.user + '</td>' +
                    '<td>' + proc.pid + '</td>' +
                    '<td>' + proc.cpu + '%</td>' +
                    '<td>' + proc.memory + '%</td>' +
                    '<td title="' + proc.command + '">' + (proc.command.length > 30 ? proc.command.substring(0, 30) + '...' : proc.command) + '</td>';
            });
        }
        
        function updateRawData(data) {
            document.getElementById('rawFilesystemData').value = JSON.stringify(data.hosts_data, null, 2);
            document.getElementById('rawUpdatesData').value = JSON.stringify(data.updates_data, null, 2);
            document.getElementById('rawProcessesData').value = JSON.stringify(data.processes_data, null, 2);
        }
        
        function updateSettingsUI() {
            document.getElementById('criticalThreshold').value = currentSettings.critical_threshold;
            document.getElementById('warningThreshold').value = currentSettings.warning_threshold;
            document.getElementById('cpuHighThreshold').value = currentSettings.cpu_high_threshold;
            document.getElementById('cpuMediumThreshold').value = currentSettings.cpu_medium_threshold;
            document.getElementById('memoryHighThreshold').value = currentSettings.memory_high_threshold;
            document.getElementById('memoryMediumThreshold').value = currentSettings.memory_medium_threshold;
            document.getElementById('autoRefreshCheck').checked = currentSettings.auto_refresh_enabled;
            document.getElementById('intervalSelect').value = currentSettings.refresh_interval;
        }
        
        // Settings functions exactly like desktop
        function applyThresholds() {
            const critical = parseInt(document.getElementById('criticalThreshold').value);
            const warning = parseInt(document.getElementById('warningThreshold').value);
            
            if (warning >= critical) {
                alert('Warning threshold must be less than critical threshold');
                return;
            }
            
            currentSettings.critical_threshold = critical;
            currentSettings.warning_threshold = warning;
            
            updateSettings();
            updateFilesystemOverview(currentData.hosts_data || {});
            onHostSelected();
        }
        
        function applyProcessThresholds() {
            const cpuHigh = parseInt(document.getElementById('cpuHighThreshold').value);
            const cpuMedium = parseInt(document.getElementById('cpuMediumThreshold').value);
            const memoryHigh = parseInt(document.getElementById('memoryHighThreshold').value);
            const memoryMedium = parseInt(document.getElementById('memoryMediumThreshold').value);
            
            if (cpuMedium >= cpuHigh || memoryMedium >= memoryHigh) {
                alert('Medium thresholds must be less than high thresholds');
                return;
            }
            
            currentSettings.cpu_high_threshold = cpuHigh;
            currentSettings.cpu_medium_threshold = cpuMedium;
            currentSettings.memory_high_threshold = memoryHigh;
            currentSettings.memory_medium_threshold = memoryMedium;
            
            updateSettings();
            onProcessesHostSelected();
        }
        
        function updateSettings() {
            fetch('/api/settings', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(currentSettings)
            }).catch(error => console.error('Error updating settings:', error));
        }
        
        // Auto-refresh exactly like desktop
        function toggleAutoRefresh() {
            const checkbox = document.getElementById('autoRefreshCheck');
            currentSettings.auto_refresh_enabled = checkbox.checked;
            
            if (autoRefreshInterval) {
                clearInterval(autoRefreshInterval);
                autoRefreshInterval = null;
            }
            
            if (checkbox.checked) {
                autoRefreshInterval = setInterval(refreshData, currentSettings.refresh_interval * 1000);
            }
            
            updateSettings();
        }
        
        function updateInterval() {
            const interval = parseInt(document.getElementById('intervalSelect').value);
            currentSettings.refresh_interval = interval;
            
            if (currentSettings.auto_refresh_enabled) {
                toggleAutoRefresh(); // Restart with new interval
            }
            
            updateSettings();
        }
        
        // Utility functions
        function refreshUpdates() {
            refreshData(); // In desktop version, this might be more specific
        }
        
        function refreshProcesses() {
            refreshData(); // In desktop version, this might be more specific
        }
        
        function exportData(type) {
            const url = '/api/export/' + type;
            window.open(url, '_blank');
        }
        
        function updateStatus(message) {
            document.getElementById('statusLabel').textContent = message;
        }
        
        function showLoading(show) {
            document.getElementById('loadingIndicator').style.display = show ? 'block' : 'none';
        }
    </script>
</body>
</html>'''
        
        return AnsibleWebHandler
    
    def refresh_data_background(self):
        """Background data refresh exactly like desktop"""
        if self.is_refreshing:
            return
            
        self.is_refreshing = True
        try:
            result = self.data_manager.run_ansible_command()
            if result:
                self.hosts_data = result.get('hosts_data', {})
                self.updates_data = result.get('updates_data', {})
                self.processes_data = result.get('processes_data', {})
                self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        except Exception as e:
            print(f"Background refresh error: {e}")
        finally:
            self.is_refreshing = False
    
    def generate_csv(self):
        """Generate CSV export exactly like desktop"""
        lines = []
        lines.append("Host,Filesystem,Size,Used,Available,Use%,Mounted,Status")
        
        for host, filesystems in self.hosts_data.items():
            for fs in filesystems:
                use_percent_str = fs['use_percent'].rstrip('%')
                try:
                    use_percent = int(use_percent_str) if use_percent_str.isdigit() else 0
                except:
                    use_percent = 0
                
                if use_percent >= self.critical_threshold:
                    status = "CRITICAL"
                elif use_percent >= self.warning_threshold:
                    status = "WARNING"
                else:
                    status = "HEALTHY"
                
                lines.append(f"{host},{fs['filesystem']},{fs['size']},{fs['used']},{fs['available']},{fs['use_percent']},{fs['mounted_on']},{status}")
        
        return '\n'.join(lines)
    
    def generate_report(self):
        """Generate comprehensive report exactly like desktop"""
        lines = []
        lines.append("ANSIBLE SYSTEM MONITOR - COMPREHENSIVE REPORT")
        lines.append("=" * 80)
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"Thresholds: Critical ≥{self.critical_threshold}%, Warning ≥{self.warning_threshold}%")
        lines.append("=" * 80)
        lines.append("")
        
        
        total_hosts = len(self.hosts_data)
        lines.append(f"Total Hosts Monitored: {total_hosts}")
        
        if self.updates_data:
            total_updates = sum(info.get('total_updates', 0) for info in self.updates_data.values())
            total_security = sum(info.get('security_updates', 0) for info in self.updates_data.values())
            lines.append(f"Total Available Updates: {total_updates}")
            lines.append(f"Security Updates: {total_security}")
        
        lines.append("")
        lines.append("DETAILED HOST ANALYSIS")
        lines.append("=" * 50)
        
        for host, filesystems in self.hosts_data.items():
            lines.append(f"\nHOST: {host}")
            lines.append("-" * (len(host) + 6))
            lines.append("FILESYSTEM USAGE:")
            lines.append(f"{'Filesystem':<30} {'Size':<10} {'Used':<10} {'Avail':<10} {'Use%':<6} {'Status':<10} {'Mounted'}")
            lines.append("-" * 90)
            
            for fs in filesystems:
                use_percent_str = fs['use_percent'].rstrip('%')
                try:
                    use_percent = int(use_percent_str) if use_percent_str.isdigit() else 0
                except:
                    use_percent = 0
                
                if use_percent >= self.critical_threshold:
                    status = "CRITICAL"
                elif use_percent >= self.warning_threshold:
                    status = "WARNING"
                else:
                    status = "HEALTHY"
                
                lines.append(f"{fs['filesystem']:<30} {fs['size']:<10} {fs['used']:<10} {fs['available']:<10} {fs['use_percent']:<6} {status:<10} {fs['mounted_on']}")
        
        lines.append("")
        lines.append("Report generated by Ansible Lens - Web Interface")
        lines.append(f"Export time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return '\n'.join(lines)
    
    def run(self):
        """Start the enhanced web server"""
        print("🔧 " + "="*70 + " 🔧")
        print("    ANSIBLE LENS - Enhanced Web Interface")
        print("    🎯 EXACT REPLICA OF DESKTOP UI")
        print("🔧 " + "="*70 + " 🔧")
        print()
        print("🌐 Starting Enhanced Web Interface...")
        print(f"📡 Host: {self.host}")
        print(f"🔌 Port: {self.port}")
        print()
        print(f"🚀 Access your dashboard at: http://{self.host}:{self.port}")
        print("🎯 EXACT same UI and functionality as desktop version!")
        print()
        print("💡 Desktop Features Replicated:")
        print("   ✅ Exact same layout and styling")
        print("   ✅ Threshold configuration (Critical/Warning)")
        print("   ✅ Process thresholds (CPU/Memory)")
        print("   ✅ Host selection dropdowns")
        print("   ✅ Overview/Detailed View tabs")
        print("   ✅ Auto-refresh with intervals")
        print("   ✅ All export functions")
        print("   ✅ Color-coded status indicators")
        print("   ✅ Real-time data updates")
        print()
        print("⏹️  Press Ctrl+C to stop the server")
        print("-" * 70)
        
        
        threading.Thread(target=self.refresh_data_background, daemon=True).start()
        
        try:
            with socketserver.TCPServer((self.host, self.port), self.create_handler()) as httpd:
                httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Shutting down web server...")
        except Exception as e:
            print(f"❌ Error starting web server: {e}")


def start_enhanced_web(host='localhost', port=2424):
    """Factory function to start the enhanced web server"""
    server = AnsibleEnhancedWebServer(host, port)
    server.run()


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Ansible Lens Enhanced Web Interface')
    parser.add_argument('--host', default='localhost', help='Host to bind to (use 0.0.0.0 for network access)')
    parser.add_argument('--port', type=int, default=2424, help='Port to bind to')
    
    args = parser.parse_args()
    start_enhanced_web(args.host, args.port)
