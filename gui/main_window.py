# -*- coding: utf-8 -*-
"""
说人话AI编程 - 主窗口
整合代码编辑器、控制台、AI面板，提供完整的IDE功能
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QMenuBar, QMenu, QToolBar, QStatusBar, QFileDialog, QMessageBox,
    QTabWidget, QLabel, QDialog, QLineEdit, QFormLayout, QDialogButtonBox,
    QComboBox, QCheckBox, QSpinBox
)
from PyQt6.QtCore import Qt, QTimer, QSettings
from PyQt6.QtGui import QAction, QKeySequence, QShortcut, QIcon, QFont
from typing import Optional, Dict, Any
import sys
import os
import time
import webbrowser

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.code_editor import CodeEditor
from gui.console import Console
from gui.ai_panel import AIPanel
from ai_module.rule_engine import RuleEngine


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        """初始化主窗口"""
        super().__init__()
        
        # 设置
        self.settings = QSettings("说人话AI编程", "说人话AI编程")
        
        # 规则引擎
        self.rule_engine = RuleEngine()
        
        # 文件状态
        self.current_file_path = ""
        self.modified = False
        
        # 运行状态
        self.is_running = False
        
        # 代码缓存
        self.current_say_chinese_code = ""
        self.current_python_code = ""
        
        # 初始化API密钥（每次启动都要求输入）
        self.api_key = self.get_api_key()
        if not self.api_key:
            # 如果用户取消输入，退出程序
            sys.exit()
        
        self.init_ui()
        self.load_settings()
        self.create_new_file()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("说人话AI编程 v1.0 - 中文编程语言编译器")
        self.setMinimumSize(1200, 800)
        
        # 创建代码选项卡
        self.create_code_tab_widget()
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 创建工具栏
        self.create_tool_bar()
        
        # 先创建中心部件（包含代码编辑器）
        self.create_central_widget()
        
        # 创建状态栏
        self.create_status_bar()
        
        # 创建快捷键
        self.create_shortcuts()
    
    def create_menu_bar(self):
        """创建菜单栏"""
        menu_bar = self.menuBar()
        
        # 文件菜单
        file_menu = menu_bar.addMenu("📁 文件(F)")
        
        new_action = QAction("📄 新建", self)
        new_action.setShortcut("Ctrl+N")
        new_action.triggered.connect(self.new_file)
        file_menu.addAction(new_action)
        
        open_action = QAction("📂 打开", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)
        
        save_action = QAction("💾 保存", self)
        save_action.setShortcut("Ctrl+S")
        save_action.triggered.connect(self.save_file)
        file_menu.addAction(save_action)
        
        save_as_action = QAction("📝 另存为...", self)
        save_as_action.setShortcut("Ctrl+Shift+S")
        save_as_action.triggered.connect(self.save_as)
        file_menu.addAction(save_as_action)
        
        file_menu.addSeparator()
        
        # 导出子菜单
        export_menu = file_menu.addMenu("📤 导出为")
        
        export_python_action = QAction("🐍 Python代码", self)
        export_python_action.triggered.connect(lambda: self.export_code("python"))
        export_menu.addAction(export_python_action)
        
        export_cpp_action = QAction("⚙️ C++代码", self)
        export_cpp_action.triggered.connect(lambda: self.export_code("cpp"))
        export_menu.addAction(export_cpp_action)
        
        export_pdf_action = QAction("📄 PDF文档", self)
        export_pdf_action.triggered.connect(lambda: self.export_code("pdf"))
        export_menu.addAction(export_pdf_action)
        
        export_image_action = QAction("🖼️ 图片", self)
        export_image_action.triggered.connect(lambda: self.export_code("image"))
        export_menu.addAction(export_image_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("🚪 退出", self)
        exit_action.setShortcut("Alt+F4")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = menu_bar.addMenu("✏️ 编辑(E)")
        
        undo_action = QAction("↩️ 撤销", self)
        undo_action.setShortcut("Ctrl+Z")
        undo_action.triggered.connect(self.say_chinese_editor.undo)
        edit_menu.addAction(undo_action)
        
        redo_action = QAction("↪️ 重做", self)
        redo_action.setShortcut("Ctrl+Y")
        redo_action.triggered.connect(self.say_chinese_editor.redo)
        edit_menu.addAction(redo_action)
        
        edit_menu.addSeparator()
        
        cut_action = QAction("✂️ 剪切", self)
        cut_action.setShortcut("Ctrl+X")
        cut_action.triggered.connect(self.say_chinese_editor.cut)
        edit_menu.addAction(cut_action)
        
        copy_action = QAction("📋 复制", self)
        copy_action.setShortcut("Ctrl+C")
        copy_action.triggered.connect(self.say_chinese_editor.copy)
        edit_menu.addAction(copy_action)
        
        paste_action = QAction("📌 粘贴", self)
        paste_action.setShortcut("Ctrl+V")
        paste_action.triggered.connect(self.say_chinese_editor.paste)
        edit_menu.addAction(paste_action)
        
        select_all_action = QAction("🔗 全选", self)
        select_all_action.setShortcut("Ctrl+A")
        select_all_action.triggered.connect(self.say_chinese_editor.selectAll)
        edit_menu.addAction(select_all_action)
        
        edit_menu.addSeparator()
        
        format_action = QAction("📐 格式化代码", self)
        format_action.setShortcut("Ctrl+Shift+F")
        format_action.triggered.connect(self.format_code)
        edit_menu.addAction(format_action)
        
        # 运行菜单
        run_menu = menu_bar.addMenu("▶️ 运行(R)")
        
        run_action = QAction("🏃 运行", self)
        run_action.setShortcut("Ctrl+R")
        run_action.triggered.connect(self.run_code)
        run_menu.addAction(run_action)
        
        stop_action = QAction("⏹️ 停止", self)
        stop_action.setShortcut("Ctrl+Shift+R")
        stop_action.triggered.connect(lambda: self.console.end_run(success=False, error_message="用户中断"))
        run_menu.addAction(stop_action)
        
        run_menu.addSeparator()
        
        debug_action = QAction("🔍 调试运行", self)
        debug_action.setShortcut("F5")
        debug_action.triggered.connect(self.debug_run)
        run_menu.addAction(debug_action)
        
        # 示例菜单
        example_menu = menu_bar.addMenu("🎯 示例(S)")
        
        beginner_menu = example_menu.addMenu("🌱 入门示例")
        for example in self.rule_engine.获取示例代码("入门"):
            action = QAction(example.名称, self)
            action.triggered.connect(lambda checked, s=example: self.load_example(s))
            beginner_menu.addAction(action)
        
        fun_menu = example_menu.addMenu("🎉 趣味示例")
        for example in self.rule_engine.获取示例代码("趣味"):
            action = QAction(example.名称, self)
            action.triggered.connect(lambda checked, s=example: self.load_example(s))
            fun_menu.addAction(action)
        
        practical_menu = example_menu.addMenu("🛠️ 实用示例")
        for example in self.rule_engine.获取示例代码("实用"):
            action = QAction(example.名称, self)
            action.triggered.connect(lambda checked, s=example: self.load_example(s))
            practical_menu.addAction(action)
        
        # 视图菜单
        view_menu = menu_bar.addMenu("👁️ 视图(V)")
        
        minimalist_mode_action = QAction("✨ 极简模式", self)
        minimalist_mode_action.triggered.connect(lambda: self.switch_layout("极简"))
        view_menu.addAction(minimalist_mode_action)
        
        professional_mode_action = QAction("💼 专业模式", self)
        professional_mode_action.triggered.connect(lambda: self.switch_layout("专业"))
        view_menu.addAction(professional_mode_action)
        
        view_menu.addSeparator()
        
        theme_menu = view_menu.addMenu("🎨 主题")
        
        light_theme_action = QAction("☀️ 浅色", self)
        light_theme_action.triggered.connect(lambda: self.switch_theme("浅色"))
        theme_menu.addAction(light_theme_action)
        

        
        eye_care_theme_action = QAction("🌿 护眼", self)
        eye_care_theme_action.triggered.connect(lambda: self.switch_theme("护眼"))
        theme_menu.addAction(eye_care_theme_action)
        
        # 设置菜单
        settings_menu = menu_bar.addMenu("⚙️ 设置(T)")
        
        run_mode_menu = settings_menu.addMenu("🏃 运行模式")
        
        interpret_mode_action = QAction("🔍 解释调试模式", self)
        interpret_mode_action.setCheckable(True)
        interpret_mode_action.setChecked(True)
        interpret_mode_action.triggered.connect(lambda: self.set_run_mode("解释"))
        run_mode_menu.addAction(interpret_mode_action)
        
        compile_mode_action = QAction("🚀 快速编译模式", self)
        compile_mode_action.setCheckable(True)
        compile_mode_action.triggered.connect(lambda: self.set_run_mode("编译"))
        run_mode_menu.addAction(compile_mode_action)
        

        
        # 帮助菜单
        help_menu = menu_bar.addMenu("❓ 帮助(H)")
        
        syntax_help_action = QAction("📚 语法帮助        ", self)  # 添加空格增加宽度
        syntax_help_action.setShortcut("F1")
        syntax_help_action.setToolTip("显示语法帮助文档")
        syntax_help_action.triggered.connect(self.show_syntax_help)
        help_menu.addAction(syntax_help_action)
        
        help_menu.addSeparator()
        
        about_action = QAction("ℹ️ 关于", self)
        about_action.triggered.connect(self.show_about_dialog)
        help_menu.addAction(about_action)
    
    def create_tool_bar(self):
        """创建工具栏"""
        tool_bar = self.addToolBar("主工具栏")
        tool_bar.setMovable(False)
        
        # 新建
        new_button = QAction("📄 新建", self)
        new_button.setToolTip("新建文件")
        new_button.triggered.connect(self.new_file)
        tool_bar.addAction(new_button)
        
        # 打开
        open_button = QAction("📂 打开", self)
        open_button.setToolTip("打开文件")
        open_button.triggered.connect(self.open_file)
        tool_bar.addAction(open_button)
        
        # 保存
        save_button = QAction("💾 保存", self)
        save_button.setToolTip("保存文件")
        save_button.triggered.connect(self.save_file)
        tool_bar.addAction(save_button)
        
        tool_bar.addSeparator()
        
        # 运行
        self.run_button = QAction("▶ 运行", self)
        self.run_button.setToolTip("运行代码")
        self.run_button.triggered.connect(self.run_code)
        tool_bar.addAction(self.run_button)
        
        # 停止
        self.stop_button = QAction("⏹ 停止", self)
        self.stop_button.setToolTip("停止运行")
        self.stop_button.triggered.connect(lambda: self.console.end_run(success=False, error_message="用户中断"))
        self.stop_button.setEnabled(False)
        tool_bar.addAction(self.stop_button)
        
        tool_bar.addSeparator()
        
        # 格式化
        format_button = QAction("📐 格式化", self)
        format_button.setToolTip("格式化代码")
        format_button.triggered.connect(self.format_code)
        tool_bar.addAction(format_button)
        
        # AI优化
        ai_optimize_button = QAction("🤖 AI优化", self)
        ai_optimize_button.setToolTip("AI代码优化")
        ai_optimize_button.triggered.connect(self.ai_optimize_code)
        tool_bar.addAction(ai_optimize_button)
        
        tool_bar.addSeparator()
        
        # 主题切换
        theme_button = QAction("🎨 主题", self)
        theme_button.setToolTip("切换主题")
        theme_button.triggered.connect(self.cycle_theme)
        tool_bar.addAction(theme_button)
        
        tool_bar.addSeparator()
        
        # 光标位置
        self.cursor_position_label = QLabel("行: 1  列: 1")
        self.cursor_position_label.setStyleSheet("padding: 0 10px;")
        tool_bar.addWidget(self.cursor_position_label)
    
    def create_central_widget(self):
        """创建中心部件"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)  # 添加边距
        main_layout.setSpacing(5)  # 添加间距
        
        # 主分割器（水平方向）
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧：代码选项卡和控制台
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(5)
        
        # 代码选项卡
        left_layout.addWidget(self.code_tab_widget)
        
        # 控制台
        self.console = Console()
        left_layout.addWidget(self.console)
        
        main_splitter.addWidget(left_widget)
        
        # 右侧：AI面板（侧边栏）
        self.ai_panel = AIPanel(api_key=self.api_key)
        self.ai_panel.code_inserted.connect(self.insert_code)
        main_splitter.addWidget(self.ai_panel)
        
        # 设置大小比例：左侧占4/5，右侧AI助手占1/5
        main_splitter.setSizes([800, 200])
        
        main_layout.addWidget(main_splitter)
    
    def create_status_bar(self):
        """创建状态栏"""
        status_bar = self.statusBar()
        
        self.status_label = QLabel("就绪")
        status_bar.addWidget(self.status_label)
        
        status_bar.addPermanentWidget(QLabel("说人话AI编程 v1.0"))
    
    def create_shortcuts(self):
        """创建快捷键"""
        # F5 调试运行
        debug_shortcut = QShortcut(QKeySequence(Qt.Key.Key_F5), self)
        debug_shortcut.activated.connect(self.debug_run)
        
        # Ctrl+R 运行
        run_shortcut = QShortcut(QKeySequence("Ctrl+R"), self)
        run_shortcut.activated.connect(self.run_code)
    
    def create_code_tab_widget(self):
        """创建代码选项卡控件"""
        from PyQt6.QtWidgets import QTabWidget, QPlainTextEdit
        from PyQt6.QtGui import QFont
        from gui.code_editor import CodeEditor
        
        # 创建选项卡控件
        self.code_tab_widget = QTabWidget()
        # 移除固定高度，让它自动填充空间
        
        # 创建说人话AI编程代码编辑器（使用CodeEditor支持行号）
        self.say_chinese_editor = CodeEditor()
        self.say_chinese_editor.setPlaceholderText("请输入说人话AI编程代码...")
        
        # 连接信号
        self.say_chinese_editor.cursor_position_changed.connect(self.update_cursor_position)
        self.say_chinese_editor.file_modified.connect(self.on_file_modified)
        
        # 创建Python代码编辑器（只读）
        self.python_editor = QPlainTextEdit()
        self.python_editor.setFont(QFont("Microsoft YaHei", 10))
        self.python_editor.setPlaceholderText("Python代码将显示在这里...")
        self.python_editor.setReadOnly(True)
        
        # 添加选项卡
        self.code_tab_widget.addTab(self.say_chinese_editor, "说人话AI编程代码")
        self.code_tab_widget.addTab(self.python_editor, "Python代码")
        
        # 连接选项卡切换信号
        self.code_tab_widget.currentChanged.connect(self.on_tab_changed)
    
    def on_tab_changed(self, index):
        """处理选项卡切换事件
        
        Args:
            index: 选项卡索引
        """
        if index == 1:  # 切换到Python代码选项卡
            # 获取说人话AI编程代码
            say_chinese_code = self.say_chinese_editor.toPlainText()
            if say_chinese_code.strip():
                # 检查代码是否发生变化
                if say_chinese_code != self.current_say_chinese_code:
                    # 显示加载对话框
                    from PyQt6.QtWidgets import QProgressDialog
                    from PyQt6.QtCore import Qt
                    
                    progress = QProgressDialog("正在转换代码...", "取消", 0, 0, self)
                    progress.setWindowTitle("转换中")
                    progress.setWindowModality(Qt.WindowModality.WindowModal)
                    progress.setMinimumDuration(0)
                    progress.show()
                    
                    # 在后台线程中转换代码
                    from PyQt6.QtCore import QThread, pyqtSignal
                    
                    class ConvertThread(QThread):
                        finished = pyqtSignal(str)
                        
                        def __init__(self, parent, code):
                            super().__init__(parent)
                            self.code = code
                            self.parent = parent
                        
                        def run(self):
                            python_code = self.parent.convert_to_python(self.code)
                            self.finished.emit(python_code)
                
                # 创建并启动线程
                self.convert_thread = ConvertThread(self, say_chinese_code)
                
                # 初始化Python代码编辑器
                self.python_editor.setPlainText("正在转换代码...")
                
                def on_convert_finished(code):
                    if code:
                        # 清理代码，移除可能的代码块标记
                        if code.startswith("```python"):
                            code = code[9:]
                        if code.endswith("```"):
                            code = code[:-3]
                        self.python_editor.setPlainText(code)
                    else:
                        self.python_editor.setPlainText("转换失败，请检查代码")
                    progress.close()
                    # 更新缓存
                    self.current_say_chinese_code = say_chinese_code
                    self.current_python_code = code
                
                self.convert_thread.finished.connect(on_convert_finished)
                self.convert_thread.start()
            else:
                # 代码未变化，使用缓存的Python代码
                self.python_editor.setPlainText(self.current_python_code if self.current_python_code else "转换失败，请检查代码")
        else:
            self.python_editor.setPlainText("请先输入说人话AI编程代码")
    
    def load_settings(self):
        """加载设置"""
        # 恢复窗口大小和位置
        geometry = self.settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)
        
        # 加载主题
        theme = self.settings.value("theme", "浅色")
        self.switch_theme(theme)
    
    def save_settings(self):
        """保存设置"""
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("theme", self.current_theme)
    
    def get_api_key(self) -> str:
        """获取智谱API密钥并验证其有效性
        
        Returns:
            API密钥
        """
        from PyQt6.QtWidgets import QInputDialog, QMessageBox
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QLineEdit
        import httpx
        from zai import ZhipuAiClient
        
        while True:
            api_key, ok = QInputDialog.getText(
                self,
                "智谱API密钥",
                "请输入智谱API密钥（https://bigmodel.cn/usercenter/proj-mgmt/apikeys）:",
                echo=QLineEdit.EchoMode.Password
            )
            
            if not ok:
                return ""
            
            if api_key.strip():
                # 验证API密钥是否有效
                print("开始验证API密钥...")
                
                valid = self.verify_api_key(api_key.strip())
                
                if valid:
                    print("API密钥验证成功")
                    return api_key.strip()
                else:
                    QMessageBox.warning(self, "验证失败", "API密钥无效或已过期，请重新输入")
            else:
                QMessageBox.warning(self, "提示", "API密钥不能为空")
    
    def verify_api_key(self, api_key: str) -> bool:
        """验证API密钥是否有效
        
        Args:
            api_key: API密钥
            
        Returns:
            是否有效
        """
        try:
            import httpx
            from zai import ZhipuAiClient
            
            print("创建HTTP客户端...")
            # 创建一个禁用SSL验证的HTTP客户端
            http_client = httpx.Client(verify=False)
            
            print("初始化ZhipuAiClient客户端...")
            # 初始化ZhipuAiClient客户端
            client = ZhipuAiClient(api_key=api_key, http_client=http_client)
            
            print("构造测试消息...")
            # 构造一个简单的测试消息
            messages = [
                {"role": "system", "content": "你是一个AI助手"},
                {"role": "user", "content": "测试"}
            ]
            
            print("发送测试请求到智谱API...")
            # 发送测试请求
            response = client.chat.completions.create(
                model="glm-4.5-flash",
                messages=messages,
                max_tokens=10
            )
            
            print("收到API响应...")
            print(f"响应状态: 成功")
            return True
        except Exception as e:
            print(f"API密钥验证失败: {str(e)}")
            return False
    
    def create_new_file(self):
        """创建新文件"""
        self.current_file_path = ""
        self.modified = False
        self.say_chinese_editor.setPlainText('# 说人话AI编程 - 新文件\n\n# 在这里编写你的代码\n打印("你好，世界！")\n')
        self.setWindowTitle("说人话AI编程 - 未命名.srh")
    
    def new_file(self):
        """新建文件"""
        if self.check_unsaved:
            self.create_new_file()
    
    def open_file(self):
        """打开文件"""
        if not self.check_unsaved:
            return
        
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "打开文件",
            "",
            "说人话AI编程文件 (*.srh);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                self.current_file_path = file_path
                self.modified = False
                self.say_chinese_editor.setPlainText(content)
                self.setWindowTitle(f"说人话AI编程 - {os.path.basename(file_path)}")
                self.status_label.setText(f"已打开: {file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "打开失败", f"无法打开文件: {str(e)}")
    
    def save_file(self) -> bool:
        """保存文件
        
        Returns:
            是否保存成功
        """
        if not self.current_file_path:
            return self.save_as()
        
        try:
            with open(self.current_file_path, "w", encoding="utf-8") as f:
                f.write(self.say_chinese_editor.toPlainText())
            
            self.modified = False
            self.status_label.setText(f"已保存: {self.current_file_path}")
            return True
            
        except Exception as e:
            QMessageBox.critical(self, "保存失败", f"无法保存文件: {str(e)}")
            return False
    
    def save_as(self) -> bool:
        """另存为
        
        Returns:
            是否保存成功
        """
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存文件",
            self.current_file_path or "未命名.srh",
            "说人话AI编程文件 (*.srh);;所有文件 (*.*)"
        )
        
        if file_path:
            if not file_path.endswith('.srh'):
                file_path += '.srh'
            
            self.current_file_path = file_path
            
            if self.save_file():
                self.setWindowTitle(f"说人话AI编程 - {os.path.basename(file_path)}")
                return True
        
        return False
    
    def export_code(self, format: str):
        """导出代码
        
        Args:
            format: 导出格式
        """
        code = self.say_chinese_editor.toPlainText()
        
        if format == "python":
            file_path, _ = QFileDialog.getSaveFileName(
                self, "导出Python代码", "", "Python文件 (*.py);;所有文件 (*.*)"
            )
            if file_path:
                # 简单转换（实际需要完整转换器）
                converted_code = code.replace("定义 ", "").replace("如果 ", "if ").replace(" 那么:", ":")
                converted_code = converted_code.replace("否则:", "else:").replace("打印", "print")
                converted_code = converted_code.replace("循环 ", "for _ in range(").replace(" 次:", "):")
                
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(converted_code)
                self.status_label.setText(f"已导出: {file_path}")
        
        elif format == "cpp":
            QMessageBox.information(self, "提示", "C++导出功能开发中...")
        
        elif format == "pdf":
            QMessageBox.information(self, "提示", "PDF导出功能开发中...")
        
        elif format == "image":
            QMessageBox.information(self, "提示", "图片导出功能开发中...")
    
    def check_unsaved(self) -> bool:
        """检查未保存的更改
        
        Returns:
            是否可以继续
        """
        if self.modified:
            reply = QMessageBox.question(
                self,
                "未保存的更改",
                "文件有未保存的更改，是否保存？",
                QMessageBox.StandardButton.Save |
                QMessageBox.StandardButton.Discard |
                QMessageBox.StandardButton.Cancel
            )
            
            if reply == QMessageBox.StandardButton.Save:
                return self.save_file()
            elif reply == QMessageBox.StandardButton.Cancel:
                return False
        
        return True
    
    def on_file_modified(self, modified: bool):
        """处理文件修改状态
        
        Args:
            modified: 是否已修改
        """
        self.modified = modified
        title = self.windowTitle()
        if modified and not title.startswith("*"):
            self.setWindowTitle("*" + title)
        elif not modified and title.startswith("*"):
            self.setWindowTitle(title[1:])
    
    def update_cursor_position(self, line: int, column: int):
        """更新光标位置显示
        
        Args:
            line: 行号
            column: 列号
        """
        self.cursor_position_label.setText(f"行: {line}  列: {column}")
    
    def run_code(self):
        """运行代码"""
        if self.is_running:
            return
        
        code = self.say_chinese_editor.toPlainText()
        python_code = ""
        
        if not code.strip():
            QMessageBox.warning(self, "提示", "请先编写代码")
            return
        
        self.is_running = True
        self.run_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.status_label.setText("正在运行...")
        
        self.console.start_run()
        
        # 检查代码是否发生变化
        if code != self.current_say_chinese_code:
            self.console.output("正在转换代码...", "信息")
            print("开始运行代码...")
            print(f"原始代码:\n{code}")
            
            # 调用智谱API将代码转换为Python
            print("调用智谱API转换代码...")
            python_code = self.convert_to_python(code)
            if not python_code:
                print("代码转换失败")
                self.console.end_run(success=False)
                return
            
            print("代码转换成功")
            print(f"转换后的Python代码:\n{python_code}")
            
            self.console.output("代码转换完成", "成功")
            self.console.output_separator()
            self.console.output("转换后的Python代码:", "信息")
            self.console.output(python_code, "普通")
            
            # 更新缓存
            self.current_say_chinese_code = code
            self.current_python_code = python_code
        else:
            # 代码未变化，使用缓存的Python代码
            python_code = self.current_python_code
            self.console.output("使用缓存的Python代码", "信息")
            self.console.output_separator()
            self.console.output("转换后的Python代码:", "信息")
            self.console.output(python_code, "普通")
        
        self.console.output_separator()
        self.console.output("程序输出:", "信息")
        self.console.output_separator()
        
        # 运行Python代码
        try:
            print("开始执行Python代码...")
            # 创建一个临时命名空间
            namespace = {}
            # 重定向标准输出到控制台
            import sys
            from io import StringIO
            
            old_stdout = sys.stdout
            sys.stdout = StringIO()
            
            # 执行Python代码
            exec(python_code, namespace)
            
            # 获取输出
            output = sys.stdout.getvalue()
            sys.stdout = old_stdout
            
            print(f"Python代码执行完成，输出:\n{output}")
            
            # 显示输出
            if output:
                self.console.output(output, "普通")
            else:
                self.console.output("程序执行完成，无输出", "成功")
            
            self.console.end_run(success=True)
        except Exception as e:
            print(f"Python代码执行错误: {str(e)}")
            self.console.output(f"运行错误: {str(e)}", "错误")
            self.console.end_run(success=False)
        finally:
            self.is_running = False
            self.run_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.status_label.setText("运行完成")
            print("代码运行完成")
            
            # 同步Python代码到Python编辑器
            if python_code:
                self.python_editor.setPlainText(python_code)
    
    def convert_to_python(self, code: str) -> str:
        """将说人话AI编程代码转换为Python代码
        
        Args:
            code: 说人话AI编程代码
            
        Returns:
            Python代码
        """
        try:
            import httpx
            from zai import ZhipuAiClient
            
            print("创建HTTP客户端...")
            # 创建一个禁用SSL验证的HTTP客户端
            http_client = httpx.Client(verify=False)
            
            print("初始化ZhipuAiClient客户端...")
            # 初始化ZhipuAiClient客户端
            client = ZhipuAiClient(api_key=self.api_key, http_client=http_client)
            
            print("构造提示词...")
            # 构造提示词
            prompt = f"请将以下'说人话AI编程'代码转换为Python代码，只输出Python代码，不要输出其他任何内容：\n{code}"
            
            print("构造消息...")
            # 构造消息
            messages = [
                {"role": "system", "content": "你是一个代码转换助手，专门将'说人话AI编程'代码转换为Python代码。"},
                {"role": "user", "content": prompt}
            ]
            
            print("发送请求到智谱API...")
            # 使用批量输出
            response = client.chat.completions.create(
                model="glm-4.5-flash",
                messages=messages,
                max_tokens=2048
            )
            
            python_code = response.choices[0].message.content.strip()
            
            print("清理代码...")
            # 清理代码，移除可能的代码块标记
            if python_code.startswith("```python"):
                python_code = python_code[9:]
            if python_code.endswith("```"):
                python_code = python_code[:-3]
            
            print("代码转换完成")
            return python_code
        except Exception as e:
            print(f"转换错误: {str(e)}")
            self.console.output(f"转换错误: {str(e)}", "错误")
            return ""
    

    
    def debug_run(self):
        """调试运行"""
        self.run_code()
    

    
    def get_input(self, prompt: str) -> str:
        """获取用户输入
        
        Args:
            prompt: 提示文本
            
        Returns:
            用户输入
        """
        from PyQt6.QtWidgets import QInputDialog
        
        value, ok = QInputDialog.getText(self, "输入", prompt)
        return value if ok else ""
    
    def format_code(self):
        """格式化代码"""
        code = self.say_chinese_editor.toPlainText()
        formatted = self.rule_engine.格式化代码(code)
        self.say_chinese_editor.setPlainText(formatted)
        self.status_label.setText("代码已格式化")
    
    def ai_optimize_code(self):
        """AI优化代码"""
        self.ai_panel.set_code(self.say_chinese_editor.toPlainText())
        self.ai_panel.optimize_code()
    
    def insert_code(self, code: str):
        """插入代码到编辑器
        
        Args:
            code: 要插入的代码
        """
        cursor = self.say_chinese_editor.textCursor()
        cursor.insertText(code)
        self.say_chinese_editor.setFocus()
    
    def load_example(self, example):
        """加载示例代码
        
        Args:
            example: 示例对象
        """
        if self.check_unsaved:
            self.current_file_path = ""
            self.modified = False
            self.say_chinese_editor.setPlainText(example.代码)
            self.setWindowTitle(f"说人话AI编程 - {example.名称}.srh")
            self.status_label.setText(f"已加载示例: {example.名称}")
    
    def switch_layout(self, mode: str):
        """切换布局模式
        
        Args:
            mode: 布局模式
        """
        if mode == "极简":
            self.ai_panel.hide()
        else:
            self.ai_panel.show()
        
        self.status_label.setText(f"已切换到{mode}模式")
    
    def switch_theme(self, theme: str):
        """切换主题
        
        Args:
            theme: 主题名称
        """
        self.current_theme = theme
        
        if theme == "浅色":
            self.setStyleSheet("""
                QMainWindow, QWidget {
                    background-color: #FFFFFF;
                    color: #333333;
                }
                QMenuBar {
                    background-color: #F8F9FA;
                    border-bottom: 1px solid #E9ECEF;
                }
                QMenuBar::item {
                    padding: 8px 12px;
                }
                QMenuBar::item:selected {
                    background-color: #E9ECEF;
                    border-radius: 4px;
                }
                QToolBar {
                    background-color: #F8F9FA;
                    border-bottom: 1px solid #E9ECEF;
                    spacing: 8px;
                    padding: 4px;
                }
                QStatusBar {
                    background-color: #F8F9FA;
                    border-top: 1px solid #E9ECEF;
                }
                QPlainTextEdit, QTextEdit {
                    background-color: #FFFFFF;
                    color: #333333;
                    border: 1px solid #E9ECEF;
                    border-radius: 4px;
                    padding: 8px;
                }
                QSplitter::handle {
                    background-color: #E9ECEF;
                }
                QSplitter::handle:hover {
                    background-color: #DEE2E6;
                }
            """)

        elif theme == "护眼":
            self.setStyleSheet("""
                QMainWindow, QWidget {
                    background-color: #CCE8CF;
                    color: #333333;
                }
                QMenuBar {
                    background-color: #B8D8BC;
                    border-bottom: 1px solid #A8C8AD;
                }
                QMenuBar::item {
                    padding: 8px 12px;
                }
                QMenuBar::item:selected {
                    background-color: #A8C8AD;
                    border-radius: 4px;
                }
                QToolBar {
                    background-color: #B8D8BC;
                    border-bottom: 1px solid #A8C8AD;
                    spacing: 8px;
                    padding: 4px;
                }
                QStatusBar {
                    background-color: #B8D8BC;
                    border-top: 1px solid #A8C8AD;
                }
                QPlainTextEdit, QTextEdit {
                    background-color: #E8F5E9;
                    color: #2E7D32;
                    border: 1px solid #A8C8AD;
                    border-radius: 4px;
                    padding: 8px;
                }
                QSplitter::handle {
                    background-color: #A8C8AD;
                }
                QSplitter::handle:hover {
                    background-color: #98B89D;
                }
            """)
        
        self.status_label.setText(f"已切换到{theme}主题")
    
    def cycle_theme(self):
        """循环切换主题"""
        theme_list = ["浅色", "护眼"]
        current_index = theme_list.index(getattr(self, 'current_theme', '浅色'))
        next_index = (current_index + 1) % len(theme_list)
        self.switch_theme(theme_list[next_index])
    
    def set_run_mode(self, mode: str):
        """设置运行模式
        
        Args:
            mode: 运行模式
        """
        self.status_label.setText(f"已切换到{mode}模式")
    

    
    def show_syntax_help(self):
        """打开帮助文档链接"""
        webbrowser.open("https://gtgq.cc.cd/blog4")
    
    def show_about_dialog(self):
        """显示关于对话框"""
        about_text = """
说人话AI编程 v1.0

作品来自于哈尔滨工业大学附属中学校
的一个初中生

面向初中生的中文编程语言编译器

功能特点：
• 全中文语法，易于学习
• AI智能辅助编程
• 支持离线使用
• 丰富的示例代码

"""
        QMessageBox.about(self, "关于", about_text)
    
    def closeEvent(self, event):
        """关闭事件
        
        Args:
            event: 关闭事件
        """
        if self.check_unsaved:
            self.save_settings()
            event.accept()
        else:
            event.ignore()
    
    def dragEnterEvent(self, event):
        """拖拽进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event):
        """拖拽放下事件"""
        file_list = [u.toLocalFile() for u in event.mimeData().urls()]
        if file_list:
            file_path = file_list[0]
            if file_path.endswith('.srh'):
                if self.check_unsaved:
                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            content = f.read()
                        self.current_file_path = file_path
                        self.modified = False
                        self.say_chinese_editor.setPlainText(content)
                        self.setWindowTitle(f"说人话AI编程 - {os.path.basename(file_path)}")
                    except Exception as e:
                        QMessageBox.critical(self, "打开失败", f"无法打开文件: {str(e)}")


def create_main_window() -> MainWindow:
    """创建主窗口实例
    
    Returns:
        MainWindow实例
    """
    return MainWindow()


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    
    # 设置应用信息
    app.setApplicationName("说人话AI编程")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("说人话AI编程团队")
    
    # 设置字体
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())
