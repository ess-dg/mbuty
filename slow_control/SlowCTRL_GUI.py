#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on 30/09/2026

@author: francescopiscitelli
"""
###############################################################################
###############################################################################
import sys
import os
import subprocess
###############################################################################
###############################################################################

# =============================================================================
# RUNTIME PATH BOOTSTRAP
# =============================================================================
_workspace = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _workspace not in sys.path:
    sys.path.insert(0, _workspace)

###############################################################################
###############################################################################
###############################################################################
###############################################################################

from lib.colors import WARN, RESET, ERR, INFO

# Compute project root directory once
current_dir  = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '..'))

# Ensure project root is at the top of sys.path
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Top-level imports
from GUI.gui_utils import create_gui_widget, setup_dynamic_file_options
from GUI.expandable_section import ExpandableSection
from GUI.console_widgets import ANSIConsole
from lib.IOC_manager_lib import manage_IOC_service

# Determine theme mode from command-line arguments (default to "dark")
theme_mode = sys.argv[1] if len(sys.argv) > 1 else "dark"

from lib_sc.VMM_configurator import VMMSlowCtrl
from lib_sc.R5560_configurator import R5560SlowCtrl

from qtpy.QtCore import Qt, QObject, Signal, QThread
from qtpy.QtWidgets import (
    QApplication,
    QWidget,
    QLineEdit,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QCheckBox,
    QLabel,
    QPushButton,
    QToolButton,
    QSlider,
    QSplitter,
    QScrollArea,
    QFrame,
    QSizePolicy,
    QComboBox,
    QMainWindow,
    QMessageBox,
    QInputDialog,
)

try:
    from GUI import theme
except ImportError as e:
    print(f"[ERROR] Failed to import GUI.theme: {e}")
    theme = None

###############################################################################
###############################################################################
###############################################################################
###############################################################################
###############################################################################
###############################################################################

ui_config = {
    # -------------------------------------------------------------------------
    # SECTION 1: Ring Bring Up & Address Map (Foldable / Collapsible)
    # -------------------------------------------------------------------------
    "section_1": {
        "subtitle.sec1": {
            "type": "subheading",
            "label": "Ring Bring Up and Address Map",
        },
        "rbu_path": {
            "label": "RBU cfg directory",
            "type": "filePath",
            # "default": "/home/essdaq/detg_git/slow_control_driver/freia/",
            "default": "/home/essdaq/mg_tools/slow_control_driver/rbu-all/",
            "info": "Directory for ring bring up cfg.",
        },
        "rbu_file": {
            "label": "RBU cfg file",
            "type": "dropdown",
            "optionsFromPath": "rbu_path",
            "fileTypeFilter": ".json",
            "default": "cfg.json",
        },
        "rbu_run_file": {
            "label": "RBU run file",
            "type": "dropdown",
            "optionsFromPath": "rbu_path",
            "fileTypeFilter": ".sh",
            "default": "run.sh",
        },  
        "sep_1": {
            "type": "spacer",
        },
        "addr_path": {
            "label": "Address map file directory",
            "type": "filePath",
            "default": os.path.join(current_dir, "sys_regs_map"),
            "info": "Directory address map file.",
        },
        "addr_file": {
            "label": "Address map file",
            "type": "dropdown",
            "optionsFromPath": "addr_path",
            "fileTypeFilter": ".txt",
            "default": "vmm_sys_regs_map_A0v1.txt",
            "info": "Address map file.",
        },
        "sep_2": {
            "type": "spacer",
        },
        "action_ring_bring_up": {
            "type": "button_pair",
            "label1": "ring bring up",
            "key1": "btn_ring_bring_up",
            "label2": "abort",
            "key2": "btn_rbu_abort",
        },
    },
    # -------------------------------------------------------------------------
    # SECTION 2: IOC Service (Foldable / Collapsible)
    # -------------------------------------------------------------------------
    "section_2": {
        "subtitle.sec2": {"type": "subheading", "label": "IOC service"},
        # "ioc_service": {
        #     "label": "IOC service",
        #     "type": "entry",
        #     "default": "ioc-ESTIA-DtCmn_SC-IOC-002.service",
        # },
        "ioc_service": {
            "label": "IOC service",
            "type": "dropdown",
            "editable": True,
            "options": [
                "ioc-ESTIA-DtCmn_SC-IOC-002.service",
                "ioc-FREIA_SC-IOC-001.service",
            ],
            "default": "ioc-ESTIA-DtCmn_SC-IOC-002.service",
        },   
        "sep_3": {
            "type": "spacer",
        },
        "ioc_actions": {
            "type": "button_row",
            "buttons": ["start", "stop", "status", "restart"],
            "key": "btn_ioc_row",
        },
    },
    # -------------------------------------------------------------------------
    # SECTION 3: VMM Config & Controls (Foldable / Collapsible)
    # -------------------------------------------------------------------------
    "section_3": {
        "enable_sec3": {
            "type": "toggle_button",
            "label": "Activate slow control VMM",
            "default": False,
        },
        "subtitle.sec3": {
            "type": "subheading",
            "label": "VMM Config and Controls",
            "dependsOn": "enable_sec3",
        },
        "cfg_VMM_path": {
            "label": "VMM cfg directory",
            "type": "filePath",
            "default": os.path.join(current_dir, "config_VMM"),
            "info": "VMM config files json.",
            "dependsOn": "enable_sec3",
        },
        "cfg_VMM_file": {
            "label": "VMM cfg",
            "type": "dropdown",
            "optionsFromPath": "cfg_VMM_path",
            "fileTypeFilter": ".json",
            # "default": "MB.FREIA.diagonalNoSymm.json",
            "default": "MG.TREX.TestVessAndBOXbaseline.json",
            "dependsOn": "enable_sec3",
        },
        "sep_4": {
            "type": "spacer",
            "dependsOn": "enable_sec3",
        },
        "btn_toggle_power": {
            "label": "Acq ON/OFF",
            "type": "toggle_button",
            "default": False,
            "dependsOn": "enable_sec3",
        },
        "sep_5": {
            "type": "spacer",
            "dependsOn": "enable_sec3",
        },
        "btn_force_off": {
            "type": "button",
            "label": "Force Acq OFF",
            "dependsOn": "enable_sec3",
        },
        "btn_global_readers": {
            "type": "button_pair",
            "label1": "link status",
            "key1": "btn_action_22",
            "label2": "temperature",
            "key2": "btn_action_44",
            "dependsOn": "enable_sec3",
        },
        "btn_global_actions": {
            "type": "button_pair",
            "label1": "global warm init",
            "key1": "btn_action_2",
            "label2": "global hard reset",
            "key2": "btn_action_4",
            "dependsOn": "enable_sec3",
        },
        "action_warm_init": {
            "type": "action_with_fields",
            "button_key": "btn_action_3",
            "fields_key": "fields_warm_init",
            "label": "warm init",
            "button_width": 200,
            "fields": [
                {"key": "ring", "label": "ring", "default": "0", "width": 50},
                {"key": "fen", "label": "fen", "default": "0", "width": 50},
            ],
            "dependsOn": "enable_sec3",
        },
        "action_hard_reset": {
            "type": "action_with_fields",
            "button_key": "btn_action_5",
            "fields_key": "fields_hard_reset",
            "label": "hard reset",
            "button_width": 200,
            "fields": [
                {"key": "ring", "label": "ring", "default": "0", "width": 50},
                {"key": "fen", "label": "fen", "default": "0", "width": 50},
                {"key": "hybrid", "label": "hybrid", "default": "0", "width": 50},
            ],
            "dependsOn": "enable_sec3",
        },
    },
    # -------------------------------------------------------------------------
    # SECTION 4: R5560 Controls (Foldable / Collapsible)
    # -------------------------------------------------------------------------
    "section_4": {
        "enable_sec4": {
            "type": "toggle_button",
            "label": "Activate slow control R5560",
            "default": False,
        },
        "subtitle.sec4": {
            "type": "subheading",
            "label": "R5560 Config and Controls",
            "dependsOn": "enable_sec4",
        },
        "cfg_r5560_path": {
            "label": "R5560 cfg directory",
            "type": "filePath",
            "default": os.path.join(current_dir, "config_R5560"),
            "info": "R5560 config files json.",
            "dependsOn": "enable_sec4",
        },
        "cfg_R5560_file": {
            "label": "R5560 cfg",
            "type": "dropdown",
            "optionsFromPath": "cfg_r5560_path",
            "fileTypeFilter": ".json",
            "default": "example5560cfg.json",
            "dependsOn": "enable_sec4",
        },
        "sep_6": {
            "type": "spacer",
            "dependsOn": "enable_sec4",
        },
        "btn_set_registers": {
            "type": "single_button",
            "label": "set all registers",
            "button_key": "btn_set_registers",
            "button_width": 200,
            "dependsOn": "enable_sec4",
        },
        "action_set_threshold_glob": {
            "type": "action_with_fields",
            "button_key": "btn_action_6",
            "fields_key": "fields_set_threshold_glob",
            "label": "change thres glob",
            "button_width": 200,
            "fields": [
                {"key": "threshold", "label": "threshold", "default": "3000", "width": 80},
            ],
            "dependsOn": "enable_sec4",
        },
        "action_set_threshold_lcl": {
            "type": "action_with_fields",
            "button_key": "btn_action_7",
            "fields_key": "fields_set_threshold_lcl",
            "label": "change thres lcl",
            "button_width": 200,
            "fields": [
                {"key": "threshold", "label": "threshold", "default": "3000", "width": 80},
                {"key": "ring", "label": "ring", "default": "0", "width": 50},
                {"key": "fen", "label": "fen", "default": "0", "width": 50},
            ],
            "dependsOn": "enable_sec4",
        },
    },
}

###############################################################################
###############################################################################
###############################################################################
###############################################################################
###############################################################################
###############################################################################



class ConfigCreatorWidget(QWidget):

    def __init__(self, theme_manager=None, parent=None):
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.widgets = {}
        self.dependencies = {}  # { parent_key: [dependent_widget_instances] }
        self.after_widgets_created_tasks = []

        self._build_ui()
        self._setup_dependencies()  # Set up signal-slot connections for dependsOn
        self._setup_terminal_capture()
        self._apply_terminal_theme()

    def _setup_dependencies(self):
        """Connect parent toggle controls to enable/disable dependent widgets."""
        for parent_key, dependent_widgets in self.dependencies.items():
            parent_widget = self.widgets.get(parent_key)

            if not parent_widget:
                continue

            # Target the underlying toggle control inside custom wrappers if needed
            toggle_control = parent_widget
            if isinstance(parent_widget, QWidget) and not isinstance(
                parent_widget, (QPushButton, QCheckBox)
            ):
                btn = parent_widget.findChild(QPushButton)
                cb = parent_widget.findChild(QCheckBox)
                toggle_control = btn or cb or parent_widget

            # Define handler function to toggle enabled state of all dependent widgets
            def update_dependent_states(is_enabled, targets=dependent_widgets):
                state = bool(is_enabled)
                for child in targets:
                    if hasattr(child, "setEnabled"):
                        child.setEnabled(state)

            # 1. Standard QPushButton or checkable toggle button
            if hasattr(toggle_control, "toggled"):
                toggle_control.toggled.connect(update_dependent_states)
                update_dependent_states(toggle_control.isChecked())

            # 2. QCheckBox
            elif hasattr(toggle_control, "stateChanged"):
                toggle_control.stateChanged.connect(
                    lambda state, tc=toggle_control: update_dependent_states(
                        tc.isChecked()
                    )
                )
                update_dependent_states(toggle_control.isChecked())

            # 3. Custom toggle widget with a custom signal (e.g. state_changed or value_changed)
            elif hasattr(toggle_control, "state_changed"):
                toggle_control.state_changed.connect(
                    update_dependent_states
                )
                if hasattr(toggle_control, "is_checked"):
                    update_dependent_states(toggle_control.is_checked())
            elif hasattr(toggle_control, "value_changed"):
                toggle_control.value_changed.connect(
                    update_dependent_states
                )
                if hasattr(toggle_control, "get_value"):
                    update_dependent_states(toggle_control.get_value())

    def get_value_from_widget(self, key):
        widget = self.widgets.get(key)
        if widget is None:
            return ""

        if isinstance(widget, QLineEdit):
            return widget.text()
        line_edit = widget.findChild(QLineEdit)
        if line_edit:
            return line_edit.text()

        if isinstance(widget, QComboBox):
            return widget.currentText()
        combo = widget.findChild(QComboBox)
        if combo:
            return combo.currentText()

        return ""
    def get_config_paths(self):
        
      rbu_path = self.get_value_from_widget("rbu_path")
      rbu_file = self.get_value_from_widget("rbu_file")
      
      addr_path = self.get_value_from_widget("addr_path")
      addr_file = self.get_value_from_widget("addr_file")
    
      cfg_vmm_path = self.get_value_from_widget("cfg_VMM_path")
      cfg_vmm_file = self.get_value_from_widget("cfg_VMM_file")
    
      cfg_r5560_path = self.get_value_from_widget("cfg_r5560_path")
      cfg_r5560_file = self.get_value_from_widget("cfg_R5560_file")
    
      return (
          rbu_path,
          rbu_file,
          addr_path,
          addr_file,
          cfg_vmm_path,
          cfg_vmm_file,
          cfg_r5560_path,
          cfg_r5560_file,
      )

    def _build_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)

        self.splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(self.splitter)

        # Left Container: Parameters & Controls
        self.params_container = QWidget()
        params_layout = QVBoxLayout(self.params_container)
        params_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.params_grid = QGridLayout(self.scroll_content)
        self.params_grid.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.params_grid.setHorizontalSpacing(12)
        self.params_grid.setVerticalSpacing(getattr(theme, "ROW_SPACING", 10))

        self.params_grid.setColumnStretch(0, 1)
        self.params_grid.setColumnStretch(1, 4)
        self.params_grid.setColumnStretch(2, 1)

        # Header Title
        title_label = QLabel("Slow Control")
        title_label.setFont(theme.base_font(size=theme.FONT_SIZE_HEADER + 4, bold=True))
        title_label.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
        self.params_grid.addWidget(title_label, 0, 0, 1, 2, alignment=Qt.AlignHCenter)

        # Dark/Light Theme Toggle Button
        if self.theme_manager is not None:
            theme_btn = QToolButton()
            theme_btn.setText("\u263d")
            theme_btn.setToolTip("Toggle light/dark mode")
            theme_btn.setStyleSheet("font-size: 20pt;")
            theme_btn.clicked.connect(self._toggle_theme)
            self.params_grid.addWidget(theme_btn, 0, 2, alignment=Qt.AlignRight)

        # Font Size Slider
        font_row = QWidget()
        font_row_layout = QHBoxLayout(font_row)
        font_row_layout.setContentsMargins(0, 0, 0, 8)
        font_row_layout.addWidget(QLabel("Font Size:"))

        font_slider = QSlider(Qt.Horizontal)
        font_slider.setMinimum(8)
        font_slider.setMaximum(18)
        font_slider.setValue(theme.FONT_SIZE_BASE)

        font_size_label = QLabel(f"{theme.FONT_SIZE_BASE} pt")
        font_slider.valueChanged.connect(lambda v: font_size_label.setText(f"{v} pt"))
        font_slider.sliderReleased.connect(lambda: self._apply_font_size(font_slider.value()))

        font_row_layout.addWidget(font_slider)
        font_row_layout.addWidget(font_size_label)
        font_row_layout.addStretch(1)
        self.params_grid.addWidget(font_row, 1, 0, 1, 3)

        # Build Config Sections Dynamically
        current_row = 2
        sections = ["section_1", "section_2", "section_3", "section_4"]

        for idx, sec_key in enumerate(sections):
            if sec_key in ui_config:
                current_row = self._build_section(ui_config[sec_key], start_row=current_row)

                if idx < len(sections) - 1:
                    current_row = self._add_divider(current_row)

        scroll.setWidget(self.scroll_content)
        params_layout.addWidget(scroll)

        # =====================================================================
        # Right Container: Terminal Console Output (Using ANSIConsole)
        # =====================================================================
        self.terminal_frame = QGroupBox("Terminal Output Logs")
        terminal_layout = QVBoxLayout(self.terminal_frame)
        
        
        # Zoom Row for Terminal Console
        zoom_row = QWidget()
        zoom_layout = QHBoxLayout(zoom_row)
        zoom_layout.setContentsMargins(0, 0, 0, 4)
        zoom_layout.addWidget(QLabel("Zoom:"))
        
        terminal_zoom_slider = QSlider(Qt.Horizontal)
        terminal_zoom_slider.setMinimum(8)
        terminal_zoom_slider.setMaximum(20)
        terminal_zoom_slider.setValue(theme.FONT_SIZE_CONSOLE)
        zoom_layout.addWidget(terminal_zoom_slider, stretch=1)
        terminal_layout.addWidget(zoom_row)

        # Instantiate ANSIConsole instead of QPlainTextEdit
        self.terminal_text_widget = ANSIConsole(theme_manager=getattr(self, 'theme_manager', None))
        self.terminal_text_widget.setFont(theme.mono_font(size=theme.FONT_SIZE_CONSOLE))
        terminal_layout.addWidget(self.terminal_text_widget)

       # Connect Zoom Slider to update the document's default font
        terminal_zoom_slider.valueChanged.connect(
            lambda v: self.terminal_text_widget.document().setDefaultFont(theme.mono_font(size=v))
             )

        clear_btn = QPushButton("Clear Output")
        clear_btn.setFont(theme.base_font(size=theme.FONT_SIZE_BASE))
        clear_btn.clicked.connect(self.terminal_text_widget.clear_console)
        terminal_layout.addWidget(clear_btn)

        # # Instantiate ANSIConsole instead of QPlainTextEdit
        # self.terminal_text_widget = ANSIConsole(theme_manager=getattr(self, 'theme_manager', None))
        # self.terminal_text_widget.setFont(theme.mono_font(size=theme.FONT_SIZE_CONSOLE))
        # terminal_layout.addWidget(self.terminal_text_widget)

        # clear_btn = QPushButton("Clear Output")
        # clear_btn.setFont(theme.base_font(size=theme.FONT_SIZE_BASE))
        # clear_btn.clicked.connect(self.terminal_text_widget.clear_console)
        # terminal_layout.addWidget(clear_btn)

        # Assemble Splitter
        self.splitter.addWidget(self.params_container)
        self.splitter.addWidget(self.terminal_frame)
        self.splitter.setSizes([800, 600])

        # Configure mutually exclusive toggles once ALL widgets are constructed
        self._setup_mutually_exclusive_sections()

        # Execute Post-Widget Creation Tasks
        for task in self.after_widgets_created_tasks:
            task()
        self.after_widgets_created_tasks.clear()
   
 
    def _build_section(self, config_dict, start_row=0):
        # Extract collapsible settings from config_dict (defaulting to collapsible)
        is_collapsible = config_dict.get("collapsible", True)
        default_collapsed = config_dict.get("default_collapsed", True)

        # Extract section title from subheading item, or fallback to default
        section_title = "Section"
        for k, v in config_dict.items():
            if isinstance(v, dict) and v.get("type") == "subheading":
                section_title = v.get("label", section_title)
                break

        # 1. Check if section should be wrapped in ExpandableSection
        if is_collapsible:
            section_widget = ExpandableSection(
                parent=self.scroll_content,
                title_text=section_title,
                expanded=not default_collapsed,
            )
            content_parent = section_widget.get_content_frame()
        else:
            section_widget = QGroupBox(section_title)
            content_parent = section_widget

        # 2. Layout setups
        box_layout = content_parent.layout()
        if box_layout is None:
            box_layout = QVBoxLayout(content_parent)
            box_layout.setContentsMargins(4, 4, 4, 4)

        content_widget = QWidget()
        content_grid = QGridLayout(content_widget)
        content_grid.setContentsMargins(0, 0, 0, 0)
        content_grid.setHorizontalSpacing(12)
        content_grid.setVerticalSpacing(getattr(theme, "ROW_SPACING", 8))

        content_grid.setColumnStretch(0, 1)
        content_grid.setColumnStretch(1, 4)
        content_grid.setColumnStretch(2, 1)

        current_row = 0
        for key, item in config_dict.items():
            if not isinstance(item, dict):
                continue

            item_type = item.get("type")

            if item_type == "spacer":
                spacer_height = item.get("height", 14)
                spacer_widget = QWidget()
                spacer_widget.setFixedHeight(spacer_height)
                spacer_widget.setStyleSheet("background: transparent; border: none;")
                content_grid.addWidget(spacer_widget, current_row, 0, 1, 3)
                current_row += 1

            elif item_type == "toggle_button":
                current_row = self._create_toggle_button(
                    key, item, current_row, grid=content_grid
                )
            elif item_type in ("button", "single_button"):
                current_row = self._create_single_button(
                    key, item, current_row, grid=content_grid
                )
            elif item_type == "button_row":
                current_row = self._create_button_row(
                    key, item, current_row, grid=content_grid
                )
            elif item_type == "button_pair":
                current_row = self._create_button_pair(
                    key, item, current_row, grid=content_grid
                )
            elif item_type == "action_with_fields":
                current_row = self._create_action_with_fields(
                    key, item, current_row, grid=content_grid
                )
            elif item_type != "subheading":
                current_row = self._create_standard_widget(
                    key, item, current_row, grid=content_grid
                )

        box_layout.addWidget(content_widget)

        # Add the section into main params_grid spanning all 3 columns
        self.params_grid.addWidget(section_widget, start_row, 0, 1, 3)

        return start_row + 1
    
 
    # -------------------------------------------------------------------------
    # Helper Construction Methods for Custom Widget Types
    # -------------------------------------------------------------------------
    def _register_dependency(self, item, target_widget):
        """Helper to register dependencies if 'dependsOn' is set."""
        depends_on = item.get("dependsOn")
        if depends_on:
            if depends_on not in self.dependencies:
                self.dependencies[depends_on] = []
            self.dependencies[depends_on].append(target_widget)

    def _create_toggle_button(self, key, item, current_row, grid=None):
        target_grid = grid if grid is not None else self.params_grid

        label_text = item.get("label", "Toggle")
        btn = QPushButton(f"{label_text} (OFF)")
        btn.setCheckable(True)
        btn.setChecked(item.get("default", False))
        btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        btn.toggled.connect(
            lambda checked, b=btn, l=label_text: b.setText(
                f"{l} (ON)" if checked else f"{l} (OFF)"
            )
        )

        target_grid.addWidget(btn, current_row, 0, 1, 3)
        self.widgets[key] = btn
        self._register_dependency(item, btn)

        target_grid.setRowMinimumHeight(current_row + 1, 25)
        return current_row + 1

    def _create_single_button(self, key, item, current_row, grid=None):
        target_grid = grid if grid is not None else self.params_grid

        container = QWidget()
        h_layout = QHBoxLayout(container)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(8)

        btn = QPushButton(item.get("label", "Action"))
        btn.setFixedWidth(item.get("button_width", 200))
        h_layout.addWidget(btn)
        h_layout.addStretch(1)

        target_grid.addWidget(container, current_row, 0, 1, 3)
        self.widgets[item.get("button_key", key)] = btn
        self._register_dependency(item, container)

        return current_row + 1

    def _create_button_row(self, key, item, current_row, grid=None):
        target_grid = grid if grid is not None else self.params_grid

        container = QWidget()
        h_layout = QHBoxLayout(container)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(8)

        buttons_dict = {}
        for label in item.get("buttons", []):
            b = QPushButton(label)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            h_layout.addWidget(b)
            buttons_dict[label] = b

        target_grid.addWidget(container, current_row, 0, 1, 3)
        self.widgets[item.get("key", key)] = buttons_dict
        self._register_dependency(item, container)

        return current_row + 1

    def _create_button_pair(self, key, item, current_row, grid=None):
        target_grid = grid if grid is not None else self.params_grid

        container = QWidget()
        h_layout = QHBoxLayout(container)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(8)

        label1 = item.get("label1", "Button 1")
        label2 = item.get("label2", "Button 2")

        if item.get("is_toggle_1", False):
            btn1 = QPushButton(f"{label1} (OFF)")
            btn1.setCheckable(True)
            btn1.setChecked(item.get("default_1", False))
            btn1.toggled.connect(
                lambda checked, b=btn1, l=label1: b.setText(
                    f"{l} (ON)" if checked else f"{l} (OFF)"
                )
            )
        else:
            btn1 = QPushButton(label1)

        btn2 = QPushButton(label2)
        btn1.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        btn2.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        h_layout.addWidget(btn1)
        h_layout.addWidget(btn2)

        target_grid.addWidget(container, current_row, 0, 1, 3)
        self.widgets[item.get("key1", "btn_action_2")] = btn1
        self.widgets[item.get("key2", "btn_action_4")] = btn2
        self._register_dependency(item, container)

        target_grid.setRowMinimumHeight(current_row + 1, 25)
        return current_row + 1

    def _create_action_with_fields(self, key, item, current_row, grid=None):
        target_grid = grid if grid is not None else self.params_grid

        container = QWidget()
        h_layout = QHBoxLayout(container)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(8)

        btn = QPushButton(item.get("label", "Action"))
        btn.setFixedWidth(item.get("button_width", 160))
        h_layout.addWidget(btn)

        fields_dict = {}
        for field_info in item.get("fields", []):
            f_key = field_info["key"]
            f_label = QLabel(field_info.get("label", f_key) + ":")
            f_entry = QLineEdit(field_info.get("default", "0"))

            field_w = field_info.get("width", 50)
            f_entry.setFixedWidth(field_w)

            h_layout.addWidget(f_label)
            h_layout.addWidget(f_entry)
            fields_dict[f_key] = f_entry

        h_layout.addStretch(1)

        target_grid.addWidget(container, current_row, 0, 1, 3)
        self.widgets[item.get("button_key")] = btn
        self.widgets[item.get("fields_key")] = fields_dict
        self._register_dependency(item, container)

        return current_row + 1

    def _create_standard_widget(self, key, item, current_row, grid=None):
        target_grid = grid if grid is not None else self.params_grid
        parent_container = (
            target_grid.parentWidget()
            if target_grid.parentWidget()
            else self.scroll_content
        )

        res = create_gui_widget(
            parent_frame=parent_container,
            key=key,
            item=item,
            row=current_row,
        )

        if not res or res[0] is None:
            return current_row + 1

        widget_instance, _, next_row = res
        self.widgets[key] = widget_instance
        self._register_dependency(item, widget_instance)

        if item.get("type") in ["entry", "filePath", "dropdown"]:
            target_grid.removeWidget(widget_instance)
            target_grid.addWidget(widget_instance, current_row, 1, 1, 2)

            if hasattr(widget_instance, "setSizePolicy"):
                widget_instance.setSizePolicy(
                    QSizePolicy.Expanding, QSizePolicy.Fixed
                )

            for child in widget_instance.findChildren((QLineEdit, QComboBox)):
                child.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        if item.get("type") == "dropdown" and "optionsFromPath" in item:
            dynamic_path_key = item["optionsFromPath"]
            file_filter = item.get("fileTypeFilter", "")

            if dynamic_path_key in self.widgets:
                path_widget = self.widgets[dynamic_path_key]
                self.after_widgets_created_tasks.append(
                    lambda d=widget_instance, p=path_widget, ff=file_filter: (
                        setup_dynamic_file_options(d, p, ff)
                    )
                )

        return next_row

    def _add_divider(self, row):
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setFrameShadow(QFrame.Sunken)
        divider.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.params_grid.setRowMinimumHeight(row, 1)
        self.params_grid.addWidget(divider, row + 1, 0, 1, 3)
        self.params_grid.setRowMinimumHeight(row + 2, 1)

        return row + 1
  

    def _apply_font_size(self, new_size):
        theme.FONT_SIZE_BASE = new_size
        if self.theme_manager is not None:
            self.theme_manager.apply(getattr(self.theme_manager, "mode", "dark"))

    def _toggle_theme(self):
        if self.theme_manager is not None:
            self.theme_manager.toggle()
            self._apply_terminal_theme()

    
    def _apply_terminal_theme(self):
        # Force dark background for terminal log widget
        self.terminal_text_widget.setStyleSheet(
            "background-color: #121212; color: #00ff66; border: 1px solid #333;"
        )

    def _setup_terminal_capture(self):
        self.stdout_stream = StreamOutput()
        self.stdout_stream.messageWritten.connect(self._append_terminal_message)
        sys.stdout = self.stdout_stream
        sys.stderr = self.stdout_stream

        # print(f"Terminal console successfully initialized.")
     
        print(f"{INFO}Terminal console successfully initialized.{RESET}")
    
    def _append_terminal_message(self, message):
        # ANSIConsole natively parses ANSI codes, tabs, and newlines!
        self.terminal_text_widget.write(message)

    def update_dependencies(self, key, is_enabled):
        if key in self.dependencies:
            for dep_widget in self.dependencies[key]:
                dep_widget.setEnabled(is_enabled)
                
    def _log_address_map_warning(self, section_name):
        """Appends a highlighted warning message to the terminal console output."""
        msg = f"\n{INFO} {section_name} activated: Ensure you load and use the correct Address Map file.{RESET}\n"
        if hasattr(self, "terminal_text_widget"):
            self.terminal_text_widget.write(msg)
            
    def _setup_mutually_exclusive_sections(self):
        btn_sec3 = self.widgets.get("enable_sec3")
        btn_sec4 = self.widgets.get("enable_sec4")
    
        if not btn_sec3 or not btn_sec4:
            return
    
        def on_sec3_toggled(checked):
            if checked:
                if btn_sec4.isChecked():
                    btn_sec4.blockSignals(True)
                    btn_sec4.setChecked(False)
                    btn_sec4.blockSignals(False)
                    self.update_dependencies("enable_sec4", False)
    
                self._log_address_map_warning("VMM slow control")
    
            self.update_dependencies("enable_sec3", checked)
    
        def on_sec4_toggled(checked):
            if checked:
                if btn_sec3.isChecked():
                    btn_sec3.blockSignals(True)
                    btn_sec3.setChecked(False)
                    btn_sec3.blockSignals(False)
                    self.update_dependencies("enable_sec3", False)
    
                self._log_address_map_warning("R5560 slow control")
    
            self.update_dependencies("enable_sec4", checked)
    
        btn_sec3.toggled.connect(on_sec3_toggled)
        btn_sec4.toggled.connect(on_sec4_toggled)
    
        # Initial state sync
        self.update_dependencies("enable_sec3", btn_sec3.isChecked())
        self.update_dependencies("enable_sec4", btn_sec4.isChecked())      

###############################################################################
###############################################################################

class MainWindow(QMainWindow):
    
    def __init__(self, theme_manager=None):
        super().__init__()
        self.theme_manager = theme_manager

        self.config_widget = ConfigCreatorWidget(theme_manager=self.theme_manager)
        self.setCentralWidget(self.config_widget)

        self.slow_ctrl_VMM   = None
        self.slow_ctrl_R5560 = None
        
        # self.init_slow_ctrl()

        self.is_acq_running = False

        self._connect_signals()
        
        self.setWindowTitle("MBUTY - Slow Control")

###############################################################################
###############################################################################

    def init_slow_ctrl_VMM(self):
        rbu_p, rbu_f, addr_p, addr_f, cfg_vmm_p, cfg_vmm_f, _, _ = (
            self.config_widget.get_config_paths()
        )

        try:
            self.slow_ctrl_VMM = VMMSlowCtrl(
                rbu_path=rbu_p,
                rbu_file=rbu_f,
                addr_path=addr_p,
                addr_file=addr_f,
                cfg_path=cfg_vmm_p,
                cfg_file=cfg_vmm_f,
            )
        except Exception as e:
            print(f"{ERR}[ERROR] Failed to initialize VMM Slow Ctrl: {e}{RESET}")
            self.slow_ctrl_VMM = None

    def init_slow_ctrl_R5560(self):
        rbu_p, rbu_f, addr_p, addr_f, _, _, cfg_r5560_p, cfg_r5560_f = (
            self.config_widget.get_config_paths()
        )

        try:
            self.slow_ctrl_R5560 = R5560SlowCtrl(
                rbu_path=rbu_p,
                rbu_file=rbu_f,
                addr_path=addr_p,
                addr_file=addr_f,
                cfg_path=cfg_r5560_p,
                cfg_file=cfg_r5560_f,
            )
        except Exception as e:
            print(f"{ERR}[ERROR] Failed to initialize R5560 Slow Ctrl: {e}{RESET}")
            self.slow_ctrl_R5560 = None

###############################################################################
###############################################################################

    def _connect_signals(self):
        widgets = self.config_widget.widgets

        # Power toggle
        self.btn_toggle_power = widgets.get("btn_toggle_power")
        if self.btn_toggle_power:
            self.btn_toggle_power.clicked.connect(self.handle_power_toggle)

        # IOC Service action row
        ioc_buttons = widgets.get("btn_ioc_row")
        if ioc_buttons:
            for action_name, btn in ioc_buttons.items():
                btn.clicked.connect(lambda checked, act=action_name: self.handle_ioc_action(act))

        # Action Button mappings: widget_key -> handler_function
        action_bindings = {
            "btn_ring_bring_up": self.handle_ring_bring_up,
            "btn_action_22": self.handle_link_status,
            "btn_action_44": self.handle_temperature,
            "btn_action_2": self.handle_global_warm_init,
            "btn_action_4": self.handle_global_hard_reset,
            "btn_action_3": self.handle_warm_init,
            "btn_action_5": self.handle_hard_reset,
            "btn_force_off": self.handle_force_acq_off,
            "btn_set_registers": self.handle_set_registers,
            "btn_action_6": self.handle_change_threshold_glob,
            "btn_action_7": self.handle_change_threshold_lcl,
        }

        for key, handler in action_bindings.items():
            btn = widgets.get(key)
            if btn:
                btn.clicked.connect(handler)

        # Abort Button (disabled initially)
        btn_rbu_abort = widgets.get("btn_rbu_abort")
        if btn_rbu_abort:
            btn_rbu_abort.clicked.connect(self.handle_rbu_abort)
            btn_rbu_abort.setEnabled(False)
            

###############################################################################
###############################################################################           
# ----------------------------------------------------------------------------
# RBU ------------------------------------------------------------------------
# ----------------------------------------------------------------------------  

    def handle_ring_bring_up(self):
        rbu_path     = self.config_widget.get_value_from_widget("rbu_path")
        rbu_run_file = self.config_widget.get_value_from_widget("rbu_run_file")

        if not rbu_path or not rbu_run_file:
            QMessageBox.warning(self, "Missing Configuration", "Please specify a valid RBU path and run file.")
            return

        script_path = os.path.join(rbu_path, rbu_run_file)
        if not os.path.isfile(script_path):
            QMessageBox.critical(self, "File Not Found", f"The RBU run script does not exist:\n{script_path}")
            return

        # Toggle buttons state
        btn_rbu = self.config_widget.widgets.get("btn_ring_bring_up")
        btn_abort = self.config_widget.widgets.get("btn_rbu_abort")
        if btn_rbu: btn_rbu.setEnabled(False)
        if btn_abort: btn_abort.setEnabled(True)

        self.rbu_thread = QThread()
        self.rbu_worker = RBUWorker(script_path)
        self.rbu_worker.moveToThread(self.rbu_thread)

        self.rbu_thread.started.connect(self.rbu_worker.run)
        self.rbu_worker.finished.connect(self.on_rbu_finished)
        self.rbu_worker.error.connect(self.on_rbu_error)

        self.rbu_worker.finished.connect(self.rbu_thread.quit)
        self.rbu_worker.finished.connect(self.rbu_worker.deleteLater)
        self.rbu_thread.finished.connect(self.rbu_thread.deleteLater)

        self.rbu_thread.start()

    def handle_rbu_abort(self):
        if hasattr(self, 'rbu_worker') and self.rbu_worker:
            self.rbu_worker.abort()

    def on_rbu_finished(self, returncode):
        btn_rbu = self.config_widget.widgets.get("btn_ring_bring_up")
        btn_abort = self.config_widget.widgets.get("btn_rbu_abort")
        if btn_rbu: btn_rbu.setEnabled(True)
        if btn_abort: btn_abort.setEnabled(False)

        if returncode == 0:
            print(f"{INFO}[ACTION] RBU script finished.{RESET}\n")
        elif returncode == -999:
            print(f"{INFO}[ACTION] RBU script execution aborted by user.{RESET}\n")
        else:
            print(f"{ERR}[ERROR] RBU script exited with return code {returncode}.{RESET}\n")

    def on_rbu_error(self, err_msg):
        btn_rbu = self.config_widget.widgets.get("btn_ring_bring_up")
        btn_abort = self.config_widget.widgets.get("btn_rbu_abort")
        if btn_rbu: btn_rbu.setEnabled(True)
        if btn_abort: btn_abort.setEnabled(False)
        QMessageBox.critical(self, "Execution Error", f"Failed to execute RBU script:\n{err_msg}")


###############################################################################
###############################################################################
# ----------------------------------------------------------------------------
# IOC ------------------------------------------------------------------------
# ----------------------------------------------------------------------------   

    # def handle_ioc_action(self, action):
    #     service_name = self.config_widget.get_value_from_widget("ioc_service")
    #     if not service_name:
    #         QMessageBox.warning(self, "Missing Service", "Please specify a valid IOC service name.")
    #         return

    #     print(f"{INFO}[ACTION] Executing IOC action '{action}' on service '{service_name}'...{RESET}")
    #     try:
    #         manage_IOC_service(action, service_name)
    #     except Exception as e:
    #         print(f"{ERR}[ERROR] Failed to execute IOC action {action}: {e}{RESET}")

    def handle_ioc_action(self, action):
        service_name = self.config_widget.get_value_from_widget("ioc_service")
        if not service_name:
            QMessageBox.warning(self, "Missing Service", "Please specify a valid IOC service name.")
            return
    
        # Check if we already have a cached password for this session
        if not hasattr(self, "_cached_sudo_password") or not self._cached_sudo_password:
            password, ok = QInputDialog.getText(
                self, 
                "Authentication Required", 
                "Enter your sudo password to manage the IOC service:", 
                QLineEdit.Password
            )
            if not ok or not password:
                print(f"{ERR}[ACTION] Action cancelled: Sudo password required.{RESET}")
                return
            self._cached_sudo_password = password
    
        print(f"{INFO}[ACTION] Executing IOC action '{action}' on service '{service_name}'...{RESET}")
        
        try:
            success = manage_IOC_service(action, service_name, password=self._cached_sudo_password)
            
            # Optional: If password was incorrect, clear cache so they can re-enter it next time
            if not success:
                # You can inspect if it failed due to auth, or simply let them retry
                pass
                
        except Exception as e:
            print(f"{ERR}[ERROR] Failed to execute IOC action {action}: {e}{RESET}")
            # Clear cached password on exception just in case it expired/was wrong
            self._cached_sudo_password = None

###############################################################################
###############################################################################
# ----------------------------------------------------------------------------
# R5560 ----------------------------------------------------------------------
# ----------------------------------------------------------------------------

    def handle_set_registers(self):
        """Handler for configuring the R5560 digitiser registers."""
        self.init_slow_ctrl_R5560()
        if not self.slow_ctrl_R5560:
            QMessageBox.critical(
                self,
                "Hardware Error",
                "R5560SlowCtrl backend could not be initialized.",
            )
            return

        try:
            self.slow_ctrl_R5560.configureR5560()
            print(f"{INFO}[ACTION] R5560 registers configured successfully.{RESET}\n")
        except Exception as e:
            print(f"{ERR}[ERROR] Failed to configure R5560 registers: {e}{RESET}")
            QMessageBox.critical(
                self,
                "Configuration Error",
                f"Failed to set R5560 registers:\n{e}",
            )  
            
            
    def handle_change_threshold_glob(self):
        """Handler for updating the threshold on R5560 digitisers."""
        self.init_slow_ctrl_R5560()
        if not self.slow_ctrl_R5560:
            QMessageBox.critical(
                self,
                "Hardware Error",
                "R5560SlowCtrl backend could not be initialized.",
            )
            return

        # Retrieve threshold value from the fields dictionary
        threshold_val = 3000  # Default fallback value
        fields_dict = self.config_widget.widgets.get("fields_set_threshold_glob")

        if isinstance(fields_dict, dict):
            # Extract values by calling .text() on QLineEdit widgets
            values = {k: widget.text() for k, widget in fields_dict.items()}
            threshold_str = values.get("threshold", "3000")
            try:
                threshold_val = int(threshold_str)
            except ValueError:
                print(
                    f"{WARN}[WARN] Invalid threshold input '{threshold_str}'. Falling back to 3000.{RESET}"
                )
                threshold_val = 3000

        try:
            self.slow_ctrl_R5560.changeThreshold_glob(threshold=threshold_val)
            print(f"{INFO}[ACTION] Threshold changed to {threshold_val} successfully.{RESET}\n")
        except Exception as e:
            print(f"{ERR}[ERROR] Failed to change R5560 threshold: {e}{RESET}")
            QMessageBox.critical(
                self,
                "Configuration Error",
                f"Failed to change R5560 threshold:\n{e}",
            )
            
    def handle_change_threshold_lcl(self):
        """Handler for updating the threshold on specific ring and fen R5560 digitisers."""
        self.init_slow_ctrl_R5560()
        if not self.slow_ctrl_R5560:
            QMessageBox.critical(
                self,
                "Hardware Error",
                "R5560SlowCtrl backend could not be initialized.",
            )
            return

        # Retrieve inputs from the UI fields dictionary
        threshold_val = 3000
        ring          = 0
        fen           = 0

        fields_dict = self.config_widget.widgets.get("fields_set_threshold_lcl")

        if isinstance(fields_dict, dict):
            # Parse threshold
            try:
                threshold_val = int(fields_dict["threshold"].text())
            except (KeyError, ValueError):
                print(f"{WARN}[WARN] Invalid or missing threshold input. Using default 3000.{RESET}")

            # Parse ring
            try:
                ring = int(fields_dict["ring"].text())
            except (KeyError, ValueError):
                print(f"{WARN}[WARN] Invalid or missing ring input. Using default 0.{RESET}")

            # Parse fen
            try:
                fen = int(fields_dict["fen"].text())
            except (KeyError, ValueError):
                print(f"{WARN}WARN] Invalid or missing fen input. Using default 0.{RESET}")

        try:
            self.slow_ctrl_R5560.changeThreshold_lcl(
                threshold=threshold_val, ring=ring, fen=fen
            )
            print(
                f"{INFO}[ACTION] Local threshold changed to {threshold_val} for Ring {ring}, FEN {fen}.{RESET}\n"
            )
        except Exception as e:
            print(f"{ERR}[ERROR] Failed to change R5560 local threshold: {e}{RESET}")
            QMessageBox.critical(
                self,
                "Configuration Error",
                f"Failed to change R5560 local threshold:\n{e}",
            )   
            
 
###############################################################################
###############################################################################            
# ----------------------------------------------------------------------------
# VMM ------------------------------------------------------------------------
# ----------------------------------------------------------------------------            
        
    def _update_acq_toggle_ui(self, state_is_on: bool):
        """Updates the acquisition toggle button state, styling, and dependencies."""
        self.is_acq_running = state_is_on
    
        if self.btn_toggle_power:
            # 1. Update checked state and trigger Qt toggled signals for dependencies
            self.btn_toggle_power.setChecked(state_is_on)
    
            # 2. Update text and color
            if state_is_on:
                self.btn_toggle_power.setText("Stop Acquisition (ON)")
                self.btn_toggle_power.setStyleSheet(
                    "background-color: darkred; color: white; font-weight: bold;"
                )
            else:
                self.btn_toggle_power.setText("Start Acquisition (OFF)")
                self.btn_toggle_power.setStyleSheet(
                    "background-color: darkgreen; color: white; font-weight: bold;"
                )

    def handle_power_toggle(self):
        
        self.init_slow_ctrl_VMM()
        if self.slow_ctrl_VMM is None:
            QMessageBox.critical(self, "Hardware Error", "VMMSlowCtrl backend could not be initialized.")
            return

        self.btn_toggle_power.setEnabled(False)
        target_state = not self.is_acq_running

        self.thread = QThread()
        self.worker = AcquisitionWorker(self.slow_ctrl_VMM, target_state)
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.on_acq_toggle_finished)
        self.worker.error.connect(self.on_acq_toggle_error)

        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()
    
    def handle_force_acq_off(self):
        self.init_slow_ctrl_VMM()
        if self.slow_ctrl_VMM is None:
            QMessageBox.critical(self, "Hardware Error", "VMMSlowCtrl backend could not be initialized.")
            return

        if self.btn_toggle_power:
            self.btn_toggle_power.setEnabled(False)

        target_state = False  # Hardcoded to turn acquisition OFF

        self.thread = QThread()
        self.worker = AcquisitionWorker(self.slow_ctrl_VMM, target_state)
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.on_acq_toggle_finished)
        self.worker.error.connect(self.on_acq_toggle_error)

        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()
    
    def on_acq_toggle_finished(self, state_is_on):
        self.btn_toggle_power.setEnabled(True)
        self._update_acq_toggle_ui(state_is_on)
        if state_is_on:
            print(f"{INFO}[ACTION] Acquisition started successfully.{RESET}\n")
        else:
            print(f"{INFO}[ACTION] Acquisition stopped successfully.{RESET}\n")

    def on_acq_toggle_error(self, err_msg):
        self.btn_toggle_power.setEnabled(True)
        QMessageBox.critical(self, "Acquisition Error", f"Failed to toggle acquisition:\n{err_msg}")


    def handle_link_status(self):
           self.init_slow_ctrl_VMM()
           if self.slow_ctrl_VMM:
               self.slow_ctrl_VMM.link_status_glob()
               # self._update_acq_toggle_ui(False)
               
    def handle_temperature(self):
           self.init_slow_ctrl_VMM()
           if self.slow_ctrl_VMM:
               # print(f"{INFO}... this action takes a moment, be patient!{RESET}")
               self.slow_ctrl_VMM.temperatures_glob()
               self._update_acq_toggle_ui(False)           

    def handle_global_warm_init(self):
        self.init_slow_ctrl_VMM()
        if self.slow_ctrl_VMM:
            self.slow_ctrl_VMM.warm_init_glob()
            self._update_acq_toggle_ui(False)

    def handle_global_hard_reset(self):
        self.init_slow_ctrl_VMM()
        if self.slow_ctrl_VMM:
            self.slow_ctrl_VMM.hard_reset_glob()
            self._update_acq_toggle_ui(False)

    def handle_warm_init(self):
        self.init_slow_ctrl_VMM()
        if not self.slow_ctrl_VMM:
            QMessageBox.critical(self, "Hardware Error", "VMMSlowCtrl backend is not initialized.")
            return
        fields = self.config_widget.widgets.get("fields_warm_init", {})
        try:
            ring = int(fields.get("ring").text()) if "ring" in fields else 0
            fen  = int(fields.get("fen").text()) if "fen" in fields else 0
            self.slow_ctrl_VMM.warm_init(ring, fen)
            self._update_acq_toggle_ui(False)
        except ValueError:
            print(f"{ERR}[ERROR] Ring and FEN must be integers.{RESET}")

    def handle_hard_reset(self):
        self.init_slow_ctrl_VMM()
        if not self.slow_ctrl_VMM:
            QMessageBox.critical(self, "Hardware Error", "VMMSlowCtrl backend is not initialized.")
            return
        fields = self.config_widget.widgets.get("fields_hard_reset", {})
        try:
            ring = int(fields.get("ring").text()) if "ring" in fields else 0
            fen = int(fields.get("fen").text()) if "fen" in fields else 0
            hybrid = int(fields.get("hybrid").text()) if "hybrid" in fields else 0
            self.slow_ctrl_VMM.hard_reset(ring, fen, hybrid)
            self._update_acq_toggle_ui(False)
        except ValueError:
            print(f"{ERR}[ERROR] Ring, FEN, and Hybrid must be integers.{RESET}")
           
            
           
###############################################################################
###############################################################################    
###############################################################################
###############################################################################

class StreamOutput(QObject):
    messageWritten = Signal(str)

    def write(self, text):
        self.messageWritten.emit(str(text))

    def flush(self):
        pass

###############################################################################
###############################################################################

class AcquisitionWorker(QObject):
    finished = Signal(bool)
    error = Signal(str)

    def __init__(self, slow_ctrl_VMM, target_state):
        super().__init__()
        self.slow_ctrl_VMM = slow_ctrl_VMM
        self.target_state = target_state

    def run(self):
        try:
            if self.target_state:
                self.slow_ctrl_VMM.acq_on()
            else:
                self.slow_ctrl_VMM.acq_off()
            self.finished.emit(self.target_state)
        except Exception as e:
            self.error.emit(str(e))


###############################################################################
###############################################################################
    
class RBUWorker(QObject):
    finished = Signal(int)
    error = Signal(str)

    def __init__(self, script_path):
        super().__init__()
        self.script_path = script_path
        self.process = None
        self._is_aborted = False

    def run(self):
        try:
            print(f"{INFO}[ACTION] Executing RBU script: {self.script_path}{RESET}")
            script_dir = os.path.dirname(self.script_path)
            
            # self.process = subprocess.Popen(
            #     ["bash", self.script_path],
            #     stdin=subprocess.DEVNULL,
            #     stdout=subprocess.PIPE,
            #     stderr=subprocess.STDOUT,
            #     text=True,
            #     bufsize=1,
            #     cwd=script_dir
            # )
            
            # Copy current environment and ensure PYTHONPATH includes the driver path
            env = os.environ.copy()
            driver_root = os.path.dirname(script_dir) # /opt/bifro_tools/slow_control_driver
            existing_pythonpath = env.get("PYTHONPATH", "")
            env["PYTHONPATH"] = (
                f"{driver_root}:{existing_pythonpath}"
                if existing_pythonpath
                else driver_root
                )

            self.process = subprocess.Popen(
              ["bash", self.script_path],
              stdin=subprocess.DEVNULL,
              stdout=subprocess.PIPE,
              stderr=subprocess.STDOUT,
              text=True,
              bufsize=1,
              cwd=script_dir,
              env=env,  # <--- pass the enriched environment here
            )
            
            while True:
                if self._is_aborted:
                    break
                line = self.process.stdout.readline()
                if not line and self.process.poll() is not None:
                    break
                if line:
                    print(line, end="")

            if self._is_aborted:
                returncode = -999  # Custom code for aborted tasks
            else:
                returncode = self.process.wait()
                
            self.finished.emit(returncode)
        except Exception as e:
            if not self._is_aborted:
                self.error.emit(str(e))

    def abort(self):
        self._is_aborted = True
        if self.process and self.process.poll() is None:
            print(f"{INFO}[ACTION] Aborting RBU script process...{RESET}")
            try:
                # Terminate process group or process tree if needed, or simple terminate
                self.process.terminate()
                self.process.wait(timeout=2)
            except Exception:
                self.process.kill()

###############################################################################
###############################################################################
###############################################################################
###############################################################################            
###############################################################################
###############################################################################
###############################################################################
###############################################################################
###############################################################################
###############################################################################
    
if __name__ == "__main__":
    import sys as _sys
    from qtpy.QtWidgets import QApplication
    
    app = QApplication(_sys.argv)
    
    # Read theme mode from command-line arguments if provided
    # theme_mode = "dark"
    if len(_sys.argv) > 1:
        theme_mode = _sys.argv[1]
    else:
        theme_mode = 'dark'
        
    # print(f"DEBUG sys.argv received: {_sys.argv}")    

    # Initialize theme manager safely
    try:
        from GUI import theme
        if hasattr(theme, "ThemeManager"):
            theme_manager = theme.ThemeManager(app, mode=theme_mode)
        else:
            theme_manager = theme.ThemeMock(app, mode=theme_mode)
    except ImportError:
        # Fallback if the GUI module isn't found locally
        theme_manager = None # Or instantiate your fallback mock class here

    main_win = MainWindow(theme_manager=theme_manager)
    main_win.resize(1400, 800)
    main_win.show()
    
    # Use _sys instead of sys to match your import alias
    _sys.exit(app.exec_())
    
    