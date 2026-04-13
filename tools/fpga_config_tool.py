#!/usr/bin/env python3
"""
EDA Tool - SwadesIC FPGA Generator
Generates task.conf for FPGA flow with user-specified device layout and Tile architecture.
"""

import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QGroupBox, QFileDialog,
    QMessageBox, QFrame, QSizePolicy, QSpacerItem
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPalette, QColor, QIcon

# ---------------------------------------------------------------------------
# Default (pre-populated) values from:
#   openfpga_flow/tasks/basic_tests/generate_fabric/config/task.conf
# ---------------------------------------------------------------------------
OPENFPGA_PATH = "${PATH:OPENFPGA_PATH}"
TASK_DIR      = "${PATH:TASK_DIR}"

DEFAULTS = {
    # [GENERAL]
    "run_engine":          "openfpga_shell",
    "power_tech_file":     f"{OPENFPGA_PATH}/openfpga_flow/tech/PTM_45nm/45nm.xml",
    "power_analysis":      "true",
    "spice_output":        "false",
    "verilog_output":      "true",
    "timeout_each_job":    "20*60",
    "fpga_flow":           "vpr_blif",
    "arch_variable_file":  f"{TASK_DIR}/design_variables.yml",
    # [OpenFPGA_SHELL]
    "openfpga_shell_template":      f"{OPENFPGA_PATH}/openfpga_flow/openfpga_shell_scripts/generate_fabric_example_script.openfpga",
    "openfpga_arch_file":           f"{OPENFPGA_PATH}/openfpga_flow/openfpga_arch/k6_frac_N10_40nm_openfpga.xml",
    "openfpga_sim_setting_file":    f"{OPENFPGA_PATH}/openfpga_flow/openfpga_simulation_settings/auto_sim_openfpga.xml",
    "openfpga_verilog_output_dir":  f"{OPENFPGA_PATH}/openfpga_flow/tasks/basic_tests/generate_fabric/latest/k6_frac_N10_tileable_40nm/and2/MIN_ROUTE_CHAN_WIDTH",
    "openfpga_vpr_route_chan_width": "20",
    # [ARCHITECTURES]  — user-editable
    "arch0":               f"{OPENFPGA_PATH}/openfpga_flow/vpr_arch/k6_frac_N10_tileable_40nm.xml",
    # [BENCHMARKS]
    "bench0":              f"{OPENFPGA_PATH}/openfpga_flow/benchmarks/micro_benchmark/and2/and2.blif",
    # [SYNTHESIS_PARAM]
    "bench0_top":          "and2",
    "bench0_act":          f"{OPENFPGA_PATH}/openfpga_flow/benchmarks/micro_benchmark/and2/and2.act",
    "bench0_verilog":      f"{OPENFPGA_PATH}/openfpga_flow/benchmarks/micro_benchmark/and2/and2.v",
    # [SCRIPT_PARAM_MIN_ROUTE_CHAN_WIDTH]  (empty section, kept for compatibility)
}

USER_EDITABLE_FIELDS = {"openfpga_vpr_device_layout", "arch0"}

TASK_CONF_TEMPLATE = """\
# = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
# Configuration file for running experiments
# = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =
# timeout_each_job : FPGA Task script splits fpga flow into multiple jobs
# Each job execute fpga_flow script on combination of architecture & benchmark
# timeout_each_job is timeout for each job
# = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = = =

[GENERAL]
run_engine={run_engine}
power_tech_file = {power_tech_file}
power_analysis = {power_analysis}
spice_output={spice_output}
verilog_output={verilog_output}
timeout_each_job = {timeout_each_job}
fpga_flow={fpga_flow}
arch_variable_file={arch_variable_file}

[OpenFPGA_SHELL]
openfpga_shell_template={openfpga_shell_template}
openfpga_arch_file={openfpga_arch_file}
openfpga_sim_setting_file={openfpga_sim_setting_file}
# Use a absolute path for the Verilog netlists to be generated
# This is designed to allow the test case 'basic_tests/generate_testbench'
# to use the Verilog netlists along with testbenches in HDL simulation
openfpga_verilog_output_dir={openfpga_verilog_output_dir}
openfpga_vpr_device_layout={openfpga_vpr_device_layout}
openfpga_vpr_route_chan_width={openfpga_vpr_route_chan_width}

[ARCHITECTURES]
arch0={arch0}

[BENCHMARKS]
bench0={bench0}

[SYNTHESIS_PARAM]
bench0_top = {bench0_top}
bench0_act = {bench0_act}
bench0_verilog = {bench0_verilog}

[SCRIPT_PARAM_MIN_ROUTE_CHAN_WIDTH]
"""


# ---------------------------------------------------------------------------
# Styling helpers
# ---------------------------------------------------------------------------
STYLE_MAIN = """
QDialog {
    background-color: #1e1e2e;
}
QLabel {
    color: #cdd6f4;
    font-size: 13px;
}
QGroupBox {
    color: #89b4fa;
    font-size: 13px;
    font-weight: bold;
    border: 1px solid #313244;
    border-radius: 6px;
    margin-top: 10px;
    padding-top: 6px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}
QLineEdit {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
    font-family: monospace;
}
QLineEdit:focus {
    border: 1px solid #89b4fa;
}
QLineEdit[readOnly="true"] {
    background-color: #262637;
    color: #6c7086;
}
QLineEdit[user_field="true"] {
    background-color: #1e3a5f;
    color: #cdd6f4;
    border: 1px solid #89b4fa;
    font-weight: bold;
}
QPushButton {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 4px;
    padding: 5px 12px;
    font-size: 12px;
}
QPushButton:hover {
    background-color: #45475a;
}
QPushButton#browse_btn {
    padding: 4px 8px;
    font-size: 11px;
    min-width: 70px;
}
QPushButton#save_btn {
    background-color: #89b4fa;
    color: #1e1e2e;
    font-size: 13px;
    font-weight: bold;
    padding: 8px 28px;
    border: none;
    border-radius: 5px;
    min-width: 140px;
}
QPushButton#save_btn:hover {
    background-color: #b4d0ff;
}
QPushButton#cancel_btn {
    color: #f38ba8;
    border-color: #f38ba8;
    padding: 8px 20px;
    min-width: 100px;
}
QPushButton#cancel_btn:hover {
    background-color: #3a1e2e;
}
QFrame#separator {
    color: #313244;
}
"""


def make_label(text, bold=False):
    lbl = QLabel(text)
    if bold:
        f = lbl.font()
        f.setBold(True)
        lbl.setFont(f)
    return lbl


def make_field(value, read_only=False, user_field=False):
    le = QLineEdit(value)
    le.setReadOnly(read_only)
    if read_only:
        le.setProperty("readOnly", "true")
        le.style().unpolish(le)
        le.style().polish(le)
    if user_field:
        le.setProperty("user_field", "true")
        le.style().unpolish(le)
        le.style().polish(le)
    return le


def add_row(grid, row, label_text, widget, col_span=1):
    lbl = make_label(label_text)
    lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
    grid.addWidget(lbl, row, 0)
    if col_span > 1:
        grid.addWidget(widget, row, 1, 1, col_span)
    else:
        grid.addWidget(widget, row, 1)


# ---------------------------------------------------------------------------
# Main dialog
# ---------------------------------------------------------------------------
class FPGAConfigDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FPGA Task Configuration Generator")
        self.setMinimumWidth(820)
        self.setStyleSheet(STYLE_MAIN)
        self._fields = {}
        self._build_ui()

    # ------------------------------------------------------------------
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(10)
        root.setContentsMargins(18, 14, 18, 14)

        # ---- Title banner ----
        title = QLabel("Swadesic FPGA Configuration")
        tf = title.font()
        tf.setPointSize(15)
        tf.setBold(True)
        title.setFont(tf)
        title.setStyleSheet("color: #89b4fa; padding-bottom: 4px;")
        root.addWidget(title)

        subtitle = QLabel(
            "Fill in the <b style='color:#a6e3a1;'>highlighted</b> fields. Currently you can only change the grid and arch file"
            "All other values are pre-populated from the reference task.conf."
        )
        subtitle.setStyleSheet("color: #9399b2; font-size: 12px;")
        root.addWidget(subtitle)

        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color: #313244;")
        root.addWidget(sep)

        # ---- [GENERAL] ----
        gen_box = self._make_group("[GENERAL]")
        gen_grid = QGridLayout()
        gen_grid.setColumnStretch(1, 1)
        gen_grid.setHorizontalSpacing(10)
        gen_grid.setVerticalSpacing(6)

        self._add_ro(gen_grid, 0, "run_engine")
        self._add_ro(gen_grid, 1, "power_tech_file")
        self._add_ro(gen_grid, 2, "power_analysis")
        self._add_ro(gen_grid, 3, "spice_output")
        self._add_ro(gen_grid, 4, "verilog_output")
        self._add_ro(gen_grid, 5, "timeout_each_job")
        self._add_ro(gen_grid, 6, "fpga_flow")
        self._add_ro(gen_grid, 7, "arch_variable_file")

        gen_box.setLayout(gen_grid)
        root.addWidget(gen_box)

        # ---- [OpenFPGA_SHELL] ----
        shell_box = self._make_group("[OpenFPGA_SHELL]")
        shell_grid = QGridLayout()
        shell_grid.setColumnStretch(1, 1)
        shell_grid.setHorizontalSpacing(10)
        shell_grid.setVerticalSpacing(6)

        self._add_ro(shell_grid, 0, "openfpga_shell_template")
        self._add_ro(shell_grid, 1, "openfpga_arch_file")
        self._add_ro(shell_grid, 2, "openfpga_sim_setting_file")
        self._add_ro(shell_grid, 3, "openfpga_verilog_output_dir")
        self._add_ro(shell_grid, 4, "openfpga_vpr_route_chan_width")

        # === USER FIELD 1: openfpga_vpr_device_layout ===
        row = 5
        lbl = QLabel("openfpga_vpr_device_layout  *")
        lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl.setStyleSheet("color: #a6e3a1; font-weight: bold;")
        le = make_field("8x8", user_field=True)
        le.setPlaceholderText("e.g. 8x8  or  auto")
        self._fields["openfpga_vpr_device_layout"] = le
        shell_grid.addWidget(lbl, row, 0)
        shell_grid.addWidget(le, row, 1, 1, 2)

        shell_box.setLayout(shell_grid)
        root.addWidget(shell_box)

        # ---- [ARCHITECTURES] ----
        arch_box = self._make_group("[ARCHITECTURES]")
        arch_grid = QGridLayout()
        arch_grid.setColumnStretch(1, 1)
        arch_grid.setHorizontalSpacing(10)
        arch_grid.setVerticalSpacing(6)

        # === USER FIELD 2: arch0 ===
        lbl2 = QLabel("arch0  (VPR arch file)  *")
        lbl2.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        lbl2.setStyleSheet("color: #a6e3a1; font-weight: bold;")
        arch_le = make_field(DEFAULTS["arch0"], user_field=True)
        arch_le.setPlaceholderText("Path to .xml VPR architecture file")
        self._fields["arch0"] = arch_le
        browse_btn = QPushButton("Browse…")
        browse_btn.setObjectName("browse_btn")
        browse_btn.clicked.connect(lambda: self._browse_file(arch_le, "XML Files (*.xml);;All Files (*)"))

        arch_grid.addWidget(lbl2, 0, 0)
        arch_grid.addWidget(arch_le, 0, 1)
        arch_grid.addWidget(browse_btn, 0, 2)

        arch_box.setLayout(arch_grid)
        root.addWidget(arch_box)

        # ---- [BENCHMARKS] ----
        bench_box = self._make_group("[BENCHMARKS]")
        bench_grid = QGridLayout()
        bench_grid.setColumnStretch(1, 1)
        bench_grid.setHorizontalSpacing(10)
        bench_grid.setVerticalSpacing(6)

        self._add_ro(bench_grid, 0, "bench0")

        bench_box.setLayout(bench_grid)
        root.addWidget(bench_box)

        # ---- [SYNTHESIS_PARAM] ----
        synth_box = self._make_group("[SYNTHESIS_PARAM]")
        synth_grid = QGridLayout()
        synth_grid.setColumnStretch(1, 1)
        synth_grid.setHorizontalSpacing(10)
        synth_grid.setVerticalSpacing(6)

        self._add_ro(synth_grid, 0, "bench0_top")
        self._add_ro(synth_grid, 1, "bench0_act")
        self._add_ro(synth_grid, 2, "bench0_verilog")

        synth_box.setLayout(synth_grid)
        root.addWidget(synth_box)

        # ---- Output path ----
        out_box = self._make_group("Output")
        out_grid = QGridLayout()
        out_grid.setColumnStretch(1, 1)
        out_grid.setHorizontalSpacing(10)

        out_lbl = make_label("Save task.conf to:")
        out_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        default_out = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "generated_task.conf"
        )
        self._out_path = QLineEdit(default_out)
        self._out_path.setStyleSheet(
            "background-color:#1e3a5f; color:#cdd6f4; border:1px solid #89b4fa;"
            "border-radius:4px; padding:4px 8px; font-family:monospace; font-size:12px;"
        )
        out_browse = QPushButton("Browse…")
        out_browse.setObjectName("browse_btn")
        out_browse.clicked.connect(self._browse_output)

        out_grid.addWidget(out_lbl, 0, 0)
        out_grid.addWidget(self._out_path, 0, 1)
        out_grid.addWidget(out_browse, 0, 2)
        out_box.setLayout(out_grid)
        root.addWidget(out_box)

        # ---- Buttons ----
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        sep2.setStyleSheet("color: #313244;")
        root.addWidget(sep2)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("cancel_btn")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Generate task.conf")
        save_btn.setObjectName("save_btn")
        save_btn.clicked.connect(self._on_generate)

        btn_row.addWidget(cancel_btn)
        btn_row.addSpacing(12)
        btn_row.addWidget(save_btn)
        root.addLayout(btn_row)

    # ------------------------------------------------------------------
    def _make_group(self, title):
        box = QGroupBox(title)
        box.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        return box

    def _add_ro(self, grid, row, key):
        """Add a read-only row to a grid."""
        lbl = make_label(key + ":")
        lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        le = make_field(DEFAULTS.get(key, ""), read_only=True)
        self._fields[key] = le
        grid.addWidget(lbl, row, 0)
        grid.addWidget(le, row, 1, 1, 2)

    # ------------------------------------------------------------------
    def _browse_file(self, line_edit, file_filter):
        path, _ = QFileDialog.getOpenFileName(self, "Select File", "", file_filter)
        if path:
            line_edit.setText(path)

    def _browse_output(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save task.conf", self._out_path.text(), "Config Files (*.conf);;All Files (*)"
        )
        if path:
            self._out_path.setText(path)

    # ------------------------------------------------------------------
    def _on_generate(self):
        device_layout = self._fields["openfpga_vpr_device_layout"].text().strip()
        arch_file     = self._fields["arch0"].text().strip()
        out_path      = self._out_path.text().strip()

        if not device_layout:
            QMessageBox.warning(self, "Missing Input", "Please enter a value for openfpga_vpr_device_layout.")
            self._fields["openfpga_vpr_device_layout"].setFocus()
            return
        if not arch_file:
            QMessageBox.warning(self, "Missing Input", "Please enter an architecture file path.")
            self._fields["arch0"].setFocus()
            return
        if not out_path:
            QMessageBox.warning(self, "Missing Output Path", "Please specify an output path.")
            self._out_path.setFocus()
            return

        # Collect all values
        values = dict(DEFAULTS)
        values["openfpga_vpr_device_layout"] = device_layout
        values["arch0"] = arch_file

        content = TASK_CONF_TEMPLATE.format(**values)

        try:
            os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
            with open(out_path, "w") as f:
                f.write(content)
        except OSError as e:
            QMessageBox.critical(self, "Write Error", f"Could not write file:\n{e}")
            return

        QMessageBox.information(
            self,
            "Success",
            f"task.conf generated successfully:\n{out_path}"
        )
        self.accept()


# ---------------------------------------------------------------------------
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Dark palette fallback for window chrome
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#1e1e2e"))
    palette.setColor(QPalette.WindowText, QColor("#cdd6f4"))
    palette.setColor(QPalette.Base, QColor("#313244"))
    palette.setColor(QPalette.AlternateBase, QColor("#262637"))
    palette.setColor(QPalette.ToolTipBase, QColor("#1e1e2e"))
    palette.setColor(QPalette.ToolTipText, QColor("#cdd6f4"))
    palette.setColor(QPalette.Text, QColor("#cdd6f4"))
    palette.setColor(QPalette.Button, QColor("#313244"))
    palette.setColor(QPalette.ButtonText, QColor("#cdd6f4"))
    palette.setColor(QPalette.BrightText, QColor("#f38ba8"))
    palette.setColor(QPalette.Highlight, QColor("#89b4fa"))
    palette.setColor(QPalette.HighlightedText, QColor("#1e1e2e"))
    app.setPalette(palette)

    dlg = FPGAConfigDialog()
    sys.exit(dlg.exec_())


if __name__ == "__main__":
    main()
