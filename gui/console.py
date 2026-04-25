# -*- coding: utf-8 -*-
"""
说人话AI编程 - 运行控制台
显示运行结果、报错、耗时，支持清屏、复制、保存日志
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, 
    QPushButton, QLabel, QMenu, QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QTextCharFormat, QTextCursor, QAction
from typing import Optional
import time
from datetime import datetime


class Console(QWidget):
    """运行控制台"""
    
    # 信号
    cleared = pyqtSignal()
    
    def __init__(self, parent=None):
        """初始化控制台
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        
        self.init_ui()
        self.run_start_time = None
        self.output_buffer = []
        self.详细模式 = False  # 默认精简模式
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 工具栏
        toolbar = QWidget()
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(5, 2, 5, 2)
        
        # 标题
        title = QLabel("运行控制台")
        title.setStyleSheet("font-weight: bold; color: #333;")
        toolbar_layout.addWidget(title)
        
        toolbar_layout.addStretch()
        
        # 状态标签
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("color: #666;")
        toolbar_layout.addWidget(self.status_label)
        
        toolbar_layout.addSpacing(20)
        
        # 耗时标签
        self.time_label = QLabel("")
        self.time_label.setStyleSheet("color: #0066CC;")
        toolbar_layout.addWidget(self.time_label)
        
        toolbar_layout.addSpacing(20)
        
        # 清屏按钮
        clear_button = QPushButton("清屏")
        clear_button.setFixedHeight(24)
        clear_button.clicked.connect(self.clear)
        toolbar_layout.addWidget(clear_button)
        
        # 复制按钮
        copy_button = QPushButton("复制")
        copy_button.setFixedHeight(24)
        copy_button.clicked.connect(self.copy_all)
        toolbar_layout.addWidget(copy_button)
        
        # 模式切换按钮
        self.mode_button = QPushButton("详细模式")
        self.mode_button.setFixedHeight(24)
        self.mode_button.clicked.connect(self.toggle_mode)
        toolbar_layout.addWidget(self.mode_button)
        
        toolbar_layout.addSpacing(10)
        
        # 保存按钮
        save_button = QPushButton("保存日志")
        save_button.setFixedHeight(24)
        save_button.clicked.connect(self.save_log)
        toolbar_layout.addWidget(save_button)
        
        layout.addWidget(toolbar)
        
        # 文本区域
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        self.text_area.setFont(QFont("Consolas", 11))
        self.text_area.setStyleSheet("""
            QTextEdit {
                background-color: #1E1E1E;
                color: #D4D4D4;
                border: 1px solid #333;
            }
        """)
        self.text_area.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.text_area.customContextMenuRequested.connect(self.show_context_menu)
        
        layout.addWidget(self.text_area)
    
    def output(self, text: str, output_type: str = "普通", end: str = "\n"):
        """输出文本
        
        Args:
            text: 要输出的文本
            output_type: 输出类型（普通、错误、警告、成功）
            end: 结束符，默认为换行符
        """
        cursor = self.text_area.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        
        # 设置格式
        format = QTextCharFormat()
        
        if output_type == "错误":
            format.setForeground(QColor("#FF6B6B"))
            text = f"❌ {text}"
        elif output_type == "警告":
            format.setForeground(QColor("#FFD93D"))
            text = f"⚠️ {text}"
        elif output_type == "成功":
            format.setForeground(QColor("#6BCB77"))
            text = f"✅ {text}"
        elif output_type == "信息":
            format.setForeground(QColor("#4D96FF"))
            text = f"ℹ️ {text}"
        else:
            format.setForeground(QColor("#D4D4D4"))
        
        cursor.setCharFormat(format)
        cursor.insertText(text + end)
        
        # 滚动到底部
        self.text_area.setTextCursor(cursor)
        self.text_area.ensureCursorVisible()
        
        # 缓存输出
        self.output_buffer.append(text)
    
    def output_separator(self):
        """输出分隔线"""
        self.output("─" * 50, "普通")
    
    def output_title(self, title: str):
        """输出标题
        
        Args:
            title: 标题文本
        """
        self.output_separator()
        self.output(f"  {title}", "信息")
        self.output_separator()
    
    def start_run(self):
        """标记运行开始"""
        self.run_start_time = time.time()
        self.status_label.setText("运行中...")
        self.status_label.setStyleSheet("color: #FF6B6B; font-weight: bold;")
        self.time_label.setText("")
        
        self.output_title(f"程序开始运行 [{datetime.now().strftime('%H:%M:%S')}]")
    
    def end_run(self, success: bool = True, error_message: str = ""):
        """标记运行结束
        
        Args:
            success: 是否成功
            error_message: 错误信息
        """
        if self.run_start_time:
            elapsed = time.time() - self.run_start_time
            self.time_label.setText(f"耗时: {elapsed:.3f}秒")
        
        if success:
            self.status_label.setText("运行完成")
            self.status_label.setStyleSheet("color: #6BCB77; font-weight: bold;")
            self.output_separator()
            self.output("程序运行完成", "成功")
        else:
            self.status_label.setText("运行失败")
            self.status_label.setStyleSheet("color: #FF6B6B; font-weight: bold;")
            self.output_separator()
            self.output("程序运行出错", "错误")
            if error_message:
                self.output(error_message, "错误")
        
        self.output_separator()
        self.run_start_time = None
    
    def clear(self):
        """清空控制台"""
        self.text_area.clear()
        self.output_buffer.clear()
        self.status_label.setText("就绪")
        self.status_label.setStyleSheet("color: #666;")
        self.time_label.setText("")
        self.cleared.emit()
    
    def copy_all(self):
        """复制全部内容"""
        self.text_area.selectAll()
        self.text_area.copy()
    
    def save_log(self):
        """保存日志到文件"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存日志",
            f"运行日志_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            "文本文件;;所有文件"
        )
        
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(self.text_area.toPlainText())
                self.output(f"日志已保存到: {file_path}", "成功")
            except Exception as e:
                QMessageBox.critical(self, "保存失败", f"保存日志失败: {str(e)}")
    
    def show_context_menu(self, position):
        """显示右键菜单
        
        Args:
            position: 鼠标位置
        """
        menu = QMenu(self)
        
        copy_action = QAction("复制", self)
        copy_action.setShortcut("Ctrl+C")
        copy_action.triggered.connect(self.text_area.copy)
        copy_action.setEnabled(self.text_area.textCursor().hasSelection())
        menu.addAction(copy_action)
        
        select_all_action = QAction("全选", self)
        select_all_action.setShortcut("Ctrl+A")
        select_all_action.triggered.connect(self.text_area.selectAll)
        menu.addAction(select_all_action)
        
        menu.addSeparator()
        
        clear_action = QAction("清空控制台", self)
        clear_action.triggered.connect(self.clear)
        menu.addAction(clear_action)
        
        save_action = QAction("保存日志...", self)
        save_action.triggered.connect(self.save_log)
        menu.addAction(save_action)
        
        menu.exec(self.text_area.mapToGlobal(position))
    
    def get_content(self) -> str:
        """获取控制台内容
        
        Returns:
            控制台内容
        """
        return self.text_area.toPlainText()
    
    def toggle_mode(self):
        """切换控制台模式"""
        self.详细模式 = not self.详细模式
        if self.详细模式:
            self.mode_button.setText("精简模式")
            self.output("已切换到详细模式", "信息")
        else:
            self.mode_button.setText("详细模式")
            self.output("已切换到精简模式", "信息")
    
    def output_detail(self, text: str):
        """详细模式输出
        
        Args:
            text: 要输出的详细信息
        """
        if self.详细模式:
            self.output(f"[详细] {text}", "普通")
    
    def set_status(self, status: str, color: str = "#666"):
        """设置状态
        
        Args:
            status: 状态文本
            color: 颜色
        """
        self.status_label.setText(status)
        self.status_label.setStyleSheet(f"color: {color};")


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    
    console = Console()
    console.setWindowTitle("说人话AI编程 - 运行控制台")
    console.resize(600, 400)
    console.show()
    
    # 测试输出
    console.start_run()
    console.output("这是一条普通输出")
    console.output("这是一条警告信息", "警告")
    console.output("这是一条错误信息", "错误")
    console.output("这是一条成功信息", "成功")
    console.output("这是一条信息提示", "信息")
    console.end_run
    
    sys.exit(app.exec())
