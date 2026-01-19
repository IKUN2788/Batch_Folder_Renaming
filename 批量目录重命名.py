import sys
import os
import uuid
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFileDialog,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QSizePolicy,
    QGroupBox,
    QFormLayout,
    QHeaderView,
    QAbstractItemView,
    QStyle,
    QStyleFactory,
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt


class RenameWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("批量目录重命名")
        self.resize(900, 560)
        self.rename_tasks = []
        self.operations = []
        self.init_ui()

    def init_ui(self):
        self.setStatusBar(self.statusBar())
        self.statusBar().showMessage("选择一个目录后点击“预览”，确认无误再执行重命名")

        central = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)
        central.setLayout(main_layout)
        self.setCentralWidget(central)

        dir_group = QGroupBox("目标目录")
        dir_layout = QHBoxLayout()
        dir_layout.setContentsMargins(14, 12, 14, 14)
        dir_layout.setSpacing(10)
        dir_label = QLabel("路径")
        self.dir_edit = QLineEdit()
        self.dir_edit.setPlaceholderText("选择包含子目录的父目录（仅处理一级子目录）")
        browse_btn = QPushButton("浏览...")
        browse_btn.setIcon(self.style().standardIcon(QStyle.SP_DialogOpenButton))
        browse_btn.clicked.connect(self.browse_dir)
        dir_layout.addWidget(dir_label)
        dir_layout.addWidget(self.dir_edit, 1)
        dir_layout.addWidget(browse_btn)
        dir_group.setLayout(dir_layout)
        main_layout.addWidget(dir_group)

        op_group = QGroupBox("规则设置")
        op_group_layout = QVBoxLayout()
        op_group_layout.setContentsMargins(14, 12, 14, 14)
        op_group_layout.setSpacing(10)

        builder_form = QFormLayout()
        builder_form.setHorizontalSpacing(12)
        builder_form.setVerticalSpacing(10)

        op_label = QLabel("操作类型")
        self.op_combo = QComboBox()
        self.op_combo.addItem("前面添加", "prefix")
        self.op_combo.addItem("后面添加", "suffix")
        self.op_combo.addItem("替换", "replace")
        self.op_combo.addItem("删除字符", "delete")
        self.op_combo.setMinimumWidth(220)

        self.param1_label = QLabel("参数1")
        self.param1_edit = QLineEdit()
        self.param2_label = QLabel("参数2")
        self.param2_edit = QLineEdit()

        builder_form.addRow(op_label, self.op_combo)
        builder_form.addRow(self.param1_label, self.param1_edit)
        builder_form.addRow(self.param2_label, self.param2_edit)

        add_row = QHBoxLayout()
        add_row.addStretch()
        self.add_op_btn = QPushButton("添加规则")
        self.set_standard_icon(self.add_op_btn, "SP_FileDialogNewFolder", "SP_DialogApplyButton")
        self.add_op_btn.setFixedHeight(34)
        add_row.addWidget(self.add_op_btn)
        builder_form.addRow(QLabel(""), add_row)

        op_group_layout.addLayout(builder_form)

        self.ops_table = QTableWidget()
        self.ops_table.setColumnCount(4)
        self.ops_table.setHorizontalHeaderLabels(["顺序", "类型", "参数1", "参数2"])
        self.ops_table.setAlternatingRowColors(True)
        self.ops_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.ops_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.ops_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.ops_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.ops_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.ops_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.ops_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.ops_table.verticalHeader().setVisible(False)
        self.ops_table.setShowGrid(False)
        self.ops_table.setMinimumHeight(140)
        op_group_layout.addWidget(self.ops_table)

        op_btn_row = QHBoxLayout()
        op_btn_row.setSpacing(10)
        self.op_up_btn = QPushButton("上移")
        self.op_down_btn = QPushButton("下移")
        self.op_del_btn = QPushButton("删除")
        self.op_clear_btn = QPushButton("清空")
        self.set_standard_icon(self.op_up_btn, "SP_ArrowUp", "SP_ArrowLeft")
        self.set_standard_icon(self.op_down_btn, "SP_ArrowDown", "SP_ArrowRight")
        self.set_standard_icon(self.op_del_btn, "SP_TrashIcon", "SP_DialogCloseButton")
        self.set_standard_icon(self.op_clear_btn, "SP_DialogResetButton", "SP_BrowserReload")
        self.op_up_btn.setFixedHeight(32)
        self.op_down_btn.setFixedHeight(32)
        self.op_del_btn.setFixedHeight(32)
        self.op_clear_btn.setFixedHeight(32)
        op_btn_row.addStretch()
        op_btn_row.addWidget(self.op_up_btn)
        op_btn_row.addWidget(self.op_down_btn)
        op_btn_row.addWidget(self.op_del_btn)
        op_btn_row.addWidget(self.op_clear_btn)
        op_group_layout.addLayout(op_btn_row)

        op_group.setLayout(op_group_layout)
        main_layout.addWidget(op_group)

        self.op_combo.currentIndexChanged.connect(self.update_param_fields)
        self.update_param_fields()
        self.add_op_btn.clicked.connect(self.add_operation)
        self.op_up_btn.clicked.connect(self.move_operation_up)
        self.op_down_btn.clicked.connect(self.move_operation_down)
        self.op_del_btn.clicked.connect(self.delete_operation)
        self.op_clear_btn.clicked.connect(self.clear_operations)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        self.preview_btn = QPushButton("预览")
        self.apply_btn = QPushButton("执行重命名")
        self.set_standard_icon(self.preview_btn, "SP_FileDialogContentsView", "SP_FileDialogDetailedView")
        self.set_standard_icon(self.apply_btn, "SP_DialogApplyButton", "SP_DialogOkButton")
        self.preview_btn.setFixedHeight(34)
        self.apply_btn.setFixedHeight(34)
        btn_layout.addStretch()
        btn_layout.addWidget(self.preview_btn)
        btn_layout.addWidget(self.apply_btn)
        main_layout.addLayout(btn_layout)

        self.preview_btn.clicked.connect(self.preview_renames)
        self.apply_btn.clicked.connect(self.apply_renames)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["原目录名", "新目录名", "状态"])
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        main_layout.addWidget(self.table)

        self.apply_theme()
        self.refresh_ops_table()

    def apply_theme(self):
        QApplication.setStyle(QStyleFactory.create("Fusion"))
        font = QFont()
        font.setPointSize(10)
        QApplication.setFont(font)
        self.setStyleSheet(
            """
            QMainWindow { background: #f5f7fb; }
            QGroupBox {
                background: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
                margin-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
                color: #334155;
                font-weight: 600;
            }
            QLabel { color: #334155; }
            QLineEdit, QComboBox {
                background: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                padding: 7px 10px;
                min-height: 20px;
            }
            QLineEdit:focus, QComboBox:focus { border: 1px solid #4f46e5; }
            QPushButton {
                background: #4f46e5;
                color: #ffffff;
                border: none;
                border-radius: 10px;
                padding: 8px 14px;
                font-weight: 600;
            }
            QPushButton:hover { background: #4338ca; }
            QPushButton:pressed { background: #3730a3; }
            QPushButton:disabled { background: #94a3b8; color: #f8fafc; }
            QTableWidget {
                background: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
                selection-background-color: #e0e7ff;
                selection-color: #0f172a;
                gridline-color: transparent;
            }
            QHeaderView::section {
                background: #f1f5f9;
                color: #334155;
                border: none;
                padding: 8px 10px;
                font-weight: 600;
            }
            QTableWidget::item { padding-left: 8px; padding-right: 8px; }
            QStatusBar { background: transparent; color: #475569; }
            """
        )

    def set_standard_icon(self, button, primary_attr, fallback_attr):
        primary = getattr(QStyle, primary_attr, None)
        fallback = getattr(QStyle, fallback_attr, None)
        enum_value = primary if primary is not None else fallback
        if enum_value is None:
            enum_value = QStyle.SP_FileIcon
        button.setIcon(self.style().standardIcon(enum_value))

    def browse_dir(self):
        directory = QFileDialog.getExistingDirectory(self, "选择目标目录")
        if directory:
            self.dir_edit.setText(directory)

    def update_param_fields(self):
        mode = self.op_combo.currentData()
        if mode == "prefix":
            self.param1_label.setText("前缀：")
            self.param1_edit.setPlaceholderText("例如：2026_")
            self.param2_edit.setText("")
            self.param2_label.hide()
            self.param2_edit.hide()
            self.param1_label.show()
            self.param1_edit.show()
        elif mode == "suffix":
            self.param1_label.setText("后缀：")
            self.param1_edit.setPlaceholderText("例如：_备份")
            self.param2_edit.setText("")
            self.param2_label.hide()
            self.param2_edit.hide()
            self.param1_label.show()
            self.param1_edit.show()
        elif mode == "replace":
            self.param1_label.setText("要替换：")
            self.param2_label.setText("替换为：")
            self.param1_edit.setPlaceholderText("例如：空格")
            self.param2_edit.setPlaceholderText("例如：_")
            self.param1_label.show()
            self.param1_edit.show()
            self.param2_label.show()
            self.param2_edit.show()
        elif mode == "delete":
            self.param1_label.setText("要删除：")
            self.param1_edit.setPlaceholderText("例如：test")
            self.param2_edit.setText("")
            self.param2_label.hide()
            self.param2_edit.hide()
            self.param1_label.show()
            self.param1_edit.show()

    def add_operation(self):
        mode = self.op_combo.currentData()
        p1 = self.param1_edit.text()
        p2 = self.param2_edit.text()

        if mode == "replace" and p1 == "":
            QMessageBox.warning(self, "提示", "“要替换”不能为空")
            return
        if mode in ("prefix", "suffix", "delete") and p1 == "":
            QMessageBox.warning(self, "提示", "参数不能为空")
            return

        self.operations.append({"mode": mode, "p1": p1, "p2": p2})
        self.refresh_ops_table(select_index=len(self.operations) - 1)
        self.param1_edit.setText("")
        self.param2_edit.setText("")
        self.statusBar().showMessage(f"已添加规则（共 {len(self.operations)} 条）", 3000)

    def get_selected_operation_index(self):
        indexes = self.ops_table.selectionModel().selectedRows()
        if not indexes:
            return None
        return indexes[0].row()

    def move_operation_up(self):
        idx = self.get_selected_operation_index()
        if idx is None or idx <= 0:
            return
        self.operations[idx - 1], self.operations[idx] = self.operations[idx], self.operations[idx - 1]
        self.refresh_ops_table(select_index=idx - 1)

    def move_operation_down(self):
        idx = self.get_selected_operation_index()
        if idx is None or idx >= len(self.operations) - 1:
            return
        self.operations[idx + 1], self.operations[idx] = self.operations[idx], self.operations[idx + 1]
        self.refresh_ops_table(select_index=idx + 1)

    def delete_operation(self):
        idx = self.get_selected_operation_index()
        if idx is None:
            return
        self.operations.pop(idx)
        new_idx = min(idx, len(self.operations) - 1) if self.operations else None
        self.refresh_ops_table(select_index=new_idx)

    def clear_operations(self):
        self.operations = []
        self.refresh_ops_table()

    def mode_to_text(self, mode):
        return {
            "prefix": "前面添加",
            "suffix": "后面添加",
            "replace": "替换",
            "delete": "删除字符",
        }.get(mode, mode)

    def refresh_ops_table(self, select_index=None):
        self.ops_table.setRowCount(0)
        for i, op in enumerate(self.operations):
            row = self.ops_table.rowCount()
            self.ops_table.insertRow(row)
            self.ops_table.setItem(row, 0, QTableWidgetItem(str(i + 1)))
            self.ops_table.setItem(row, 1, QTableWidgetItem(self.mode_to_text(op["mode"])))
            self.ops_table.setItem(row, 2, QTableWidgetItem(op.get("p1", "")))
            self.ops_table.setItem(row, 3, QTableWidgetItem(op.get("p2", "")))
        if select_index is not None and 0 <= select_index < self.ops_table.rowCount():
            self.ops_table.selectRow(select_index)
        self.op_up_btn.setEnabled(len(self.operations) > 0)
        self.op_down_btn.setEnabled(len(self.operations) > 0)
        self.op_del_btn.setEnabled(len(self.operations) > 0)
        self.op_clear_btn.setEnabled(len(self.operations) > 0)

    def is_valid_dirname(self, name):
        if name is None:
            return False
        if name == "":
            return False
        invalid_chars = set('<>:"/\\\\|?*')
        return not any(ch in invalid_chars for ch in name)

    def apply_operations(self, name):
        new_name = name
        for op in self.operations:
            new_name = self.get_new_name(op["mode"], new_name, op.get("p1", ""), op.get("p2", ""))
        return new_name

    def get_new_name(self, mode, name, p1, p2):
        if mode == "prefix":
            if not p1:
                return name
            return p1 + name
        if mode == "suffix":
            if not p1:
                return name
            return name + p1
        if mode == "replace":
            if not p1:
                return name
            return name.replace(p1, p2)
        if mode == "delete":
            if not p1:
                return name
            return name.replace(p1, "")
        return name

    def preview_renames(self):
        base_dir = self.dir_edit.text().strip()
        if not base_dir:
            QMessageBox.warning(self, "提示", "请先选择目标目录")
            return
        if not os.path.isdir(base_dir):
            QMessageBox.warning(self, "提示", "目标目录不存在")
            return

        if not self.operations:
            QMessageBox.warning(self, "提示", "请先添加至少一条规则")
            return

        entries = os.listdir(base_dir)
        dir_names = [n for n in entries if os.path.isdir(os.path.join(base_dir, n))]

        self.table.setRowCount(0)
        self.rename_tasks = []
        new_name_counts = {}
        computed = []

        for name in dir_names:
            new_name = self.apply_operations(name)
            computed.append((name, new_name))
            new_name_counts[new_name] = new_name_counts.get(new_name, 0) + 1

        for name, new_name in computed:
            old_path = os.path.join(base_dir, name)
            new_path = os.path.join(base_dir, new_name)
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(new_name))
            status_item = QTableWidgetItem("")
            status_item.setFlags(status_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 2, status_item)
            if new_name == name:
                continue
            if not self.is_valid_dirname(new_name):
                status_item.setText("冲突：非法名称")
                continue
            if new_name_counts.get(new_name, 0) > 1:
                status_item.setText("冲突：目标重复")
                continue
            self.rename_tasks.append({"old_path": old_path, "new_path": new_path, "row": row})

        if not self.rename_tasks:
            QMessageBox.information(self, "提示", "没有需要修改的目录名")
        else:
            self.statusBar().showMessage(f"预览完成：可执行 {len(self.rename_tasks)} 项重命名", 4000)

    def apply_renames(self):
        if not self.rename_tasks:
            QMessageBox.information(self, "提示", "请先点击预览生成重命名列表")
            return

        errors = []
        tasks = list(self.rename_tasks)
        old_paths = {t["old_path"] for t in tasks}
        valid_tasks = []

        for t in tasks:
            old_path = t["old_path"]
            new_path = t["new_path"]
            row = t["row"]
            old_name = os.path.basename(old_path)
            new_name = os.path.basename(new_path)
            item = self.table.item(row, 2)

            if not os.path.exists(old_path):
                msg = "失败：原目录不存在"
                errors.append(f"{old_name} -> {new_name}: {msg}")
                item.setText(msg)
                continue

            if os.path.exists(new_path) and new_path not in old_paths:
                msg = "失败：新目录已存在"
                errors.append(f"{old_name} -> {new_name}: {msg}")
                item.setText(msg)
                continue

            valid_tasks.append(t)

        temp_map = {}
        stage1_ok = []
        for t in valid_tasks:
            old_path = t["old_path"]
            row = t["row"]
            item = self.table.item(row, 2)
            tmp_path = f"{old_path}.__renametmp__{uuid.uuid4().hex}"
            try:
                os.rename(old_path, tmp_path)
                temp_map[tmp_path] = t
                stage1_ok.append(tmp_path)
            except Exception as e:
                old_name = os.path.basename(old_path)
                new_name = os.path.basename(t["new_path"])
                msg = f"失败：{e}"
                errors.append(f"{old_name} -> {new_name}: {e}")
                item.setText(msg)

        for tmp_path in stage1_ok:
            t = temp_map[tmp_path]
            new_path = t["new_path"]
            row = t["row"]
            item = self.table.item(row, 2)
            old_name = os.path.basename(t["old_path"])
            new_name = os.path.basename(new_path)
            try:
                os.rename(tmp_path, new_path)
                item.setText("成功")
            except Exception as e:
                msg = f"失败：{e}"
                errors.append(f"{old_name} -> {new_name}: {e}")
                item.setText(msg)
                try:
                    os.rename(tmp_path, t["old_path"])
                except Exception:
                    pass

        if errors:
            QMessageBox.warning(self, "完成", "部分目录重命名失败，请查看状态列")
        else:
            QMessageBox.information(self, "完成", "所有目录重命名完成")
        self.rename_tasks = []


def main():
    app = QApplication(sys.argv)
    w = RenameWindow()
    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
