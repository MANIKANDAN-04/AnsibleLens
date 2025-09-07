import tkinter as tk
from tkinter import ttk
from typing import Dict, Any, Callable, Optional


class BaseUIComponent:
    
    def __init__(self, parent):
        self.parent = parent
    
    def setup_ui(self):
        raise NotImplementedError("Subclasses must implement setup_ui()")


class TreeViewComponent(BaseUIComponent):
    
    def __init__(self, parent, columns: list, column_widths: Dict[str, int] = None, height: int = 15):
        super().__init__(parent)
        self.columns = columns
        self.column_widths = column_widths or {}
        self.height = height
        self.tree = None
        self.v_scrollbar = None
        self.h_scrollbar = None
    
    def setup_ui(self):
        self.parent.columnconfigure(0, weight=1)
        self.parent.rowconfigure(0, weight=1)
        
        self.tree = ttk.Treeview(self.parent, columns=self.columns, show="headings", height=self.height)
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        for col in self.columns:
            self.tree.heading(col, text=col)
            width = self.column_widths.get(col, 100)
            self.tree.column(col, width=width, minwidth=50, anchor=tk.W)
        
        self.v_scrollbar = ttk.Scrollbar(self.parent, orient=tk.VERTICAL, command=self.tree.yview)
        self.v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=self.v_scrollbar.set)
        
        self.h_scrollbar = ttk.Scrollbar(self.parent, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        self.tree.configure(xscrollcommand=self.h_scrollbar.set)
        
        return self.tree
    
    def clear(self):
        if self.tree:
            for item in self.tree.get_children():
                self.tree.delete(item)
    
    def insert_item(self, values: list, tags: list = None):
        if self.tree:
            return self.tree.insert("", "end", values=values, tags=tags or [])
    
    def configure_tags(self, tag_configs: Dict[str, Dict[str, str]]):
        if self.tree:
            for tag, config in tag_configs.items():
                self.tree.tag_configure(tag, **config)


class TextWidgetComponent(BaseUIComponent):
    
    def __init__(self, parent, wrap=tk.NONE, font=("Courier", 10)):
        super().__init__(parent)
        self.wrap = wrap
        self.font = font
        self.text_widget = None
        self.v_scrollbar = None
        self.h_scrollbar = None
    
    def setup_ui(self):
        self.parent.columnconfigure(0, weight=1)
        self.parent.rowconfigure(0, weight=1)
        
        self.text_widget = tk.Text(self.parent, wrap=self.wrap, font=self.font)
        self.text_widget.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.v_scrollbar = ttk.Scrollbar(self.parent, orient=tk.VERTICAL, command=self.text_widget.yview)
        self.v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.text_widget.configure(yscrollcommand=self.v_scrollbar.set)
        
        if self.wrap == tk.NONE:
            self.h_scrollbar = ttk.Scrollbar(self.parent, orient=tk.HORIZONTAL, command=self.text_widget.xview)
            self.h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
            self.text_widget.configure(xscrollcommand=self.h_scrollbar.set)
        
        return self.text_widget
    
    def clear(self):
        if self.text_widget:
            self.text_widget.delete(1.0, tk.END)
    
    def insert_text(self, text: str, position: str = tk.END, tags: str = None):
        if self.text_widget:
            if tags:
                self.text_widget.insert(position, text, tags)
            else:
                self.text_widget.insert(position, text)
    
    def configure_tag(self, tag_name: str, **options):
        if self.text_widget:
            self.text_widget.tag_configure(tag_name, **options)


class ControlsFrame(BaseUIComponent):
    
    def __init__(self, parent, title: str = None, padding: str = "5"):
        super().__init__(parent)
        self.title = title
        self.padding = padding
        self.frame = None
    
    def setup_ui(self):
        if self.title:
            self.frame = ttk.LabelFrame(self.parent, text=self.title, padding=self.padding)
        else:
            self.frame = ttk.Frame(self.parent, padding=self.padding)
        
        return self.frame
    
    def add_button(self, text: str, command: Callable, **kwargs):
        if self.frame:
            btn = ttk.Button(self.frame, text=text, command=command, **kwargs)
            return btn
    
    def add_label(self, text: str, **kwargs):
        if self.frame:
            lbl = ttk.Label(self.frame, text=text, **kwargs)
            return lbl
    
    def add_combobox(self, textvariable: tk.StringVar, values: list, **kwargs):
        if self.frame:
            cb = ttk.Combobox(self.frame, textvariable=textvariable, values=values, **kwargs)
            return cb
    
    def add_checkbutton(self, text: str, variable: tk.BooleanVar, **kwargs):
        if self.frame:
            cb = ttk.Checkbutton(self.frame, text=text, variable=variable, **kwargs)
            return cb
    
    def add_spinbox(self, textvariable: tk.IntVar, from_: int, to: int, **kwargs):
        if self.frame:
            sb = ttk.Spinbox(self.frame, textvariable=textvariable, from_=from_, to=to, **kwargs)
            return sb


class ThresholdSettings(BaseUIComponent):
    
    def __init__(self, parent, title: str, critical_var: tk.IntVar, warning_var: tk.IntVar, 
                 apply_callback: Callable, change_callback: Callable = None):
        super().__init__(parent)
        self.title = title
        self.critical_var = critical_var
        self.warning_var = warning_var
        self.apply_callback = apply_callback
        self.change_callback = change_callback
        self.frame = None
    
    def setup_ui(self):
        self.frame = ttk.LabelFrame(self.parent, text=self.title, padding="5")
        
        ttk.Label(self.frame, text="Critical ≥").grid(row=0, column=0, padx=(0, 5))
        critical_spinbox = ttk.Spinbox(self.frame, from_=1, to=100, width=5, 
                                     textvariable=self.critical_var,
                                     command=self.change_callback or self._default_change)
        critical_spinbox.grid(row=0, column=1)
        ttk.Label(self.frame, text="%").grid(row=0, column=2, padx=(0, 10))
        
        ttk.Label(self.frame, text="Warning ≥").grid(row=0, column=3, padx=(0, 5))
        warning_spinbox = ttk.Spinbox(self.frame, from_=1, to=100, width=5, 
                                    textvariable=self.warning_var,
                                    command=self.change_callback or self._default_change)
        warning_spinbox.grid(row=0, column=4)
        ttk.Label(self.frame, text="%").grid(row=0, column=5, padx=(0, 10))
        
        apply_btn = ttk.Button(self.frame, text="Apply", command=self.apply_callback)
        apply_btn.grid(row=0, column=6, padx=(10, 0))
        
        return self.frame
    
    def _default_change(self):
        if self.change_callback:
            self.change_callback()


class SummaryLabels(BaseUIComponent):
    
    def __init__(self, parent, main_text: str = "Summary: Loading...", 
                 main_font: tuple = ("Arial", 10, "bold")):
        super().__init__(parent)
        self.main_text = main_text
        self.main_font = main_font
        self.main_label = None
        self.stats_label = None
        self.frame = None
    
    def setup_ui(self):
        self.frame = ttk.Frame(self.parent)
        
        self.main_label = ttk.Label(self.frame, text=self.main_text, font=self.main_font)
        self.main_label.pack(side=tk.LEFT)
        
        self.stats_label = ttk.Label(self.frame, text="")
        self.stats_label.pack(side=tk.RIGHT)
        
        return self.frame
    
    def update_main(self, text: str):
        if self.main_label:
            self.main_label.config(text=text)
    
    def update_stats(self, text: str):
        if self.stats_label:
            self.stats_label.config(text=text)
    
    def get_labels(self):
        return self.main_label, self.stats_label
