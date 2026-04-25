# -*- coding: utf-8 -*-
"""
说人话AI编程 - 代码编辑器
提供语法高亮、行号、自动缩进、右键菜单等功能
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, 
    QPlainTextEdit, QLabel, QMenu, QCompleter
)
from PyQt6.QtCore import Qt, pyqtSignal, QRect, QSize, QPoint, QStringListModel
from PyQt6.QtGui import (
    QFont, QColor, QTextCharFormat, QSyntaxHighlighter, 
    QTextDocument, QPainter, QTextBlock, QKeySequence, 
    QShortcut, QTextCursor, QAction, QCursor
)
from typing import List, Dict, Optional
import re


class ChineseSyntaxHighlighter(QSyntaxHighlighter):
    """中文语法高亮器"""
    
    def __init__(self, document: QTextDocument):
        """初始化语法高亮器
        
        Args:
            document: 文档对象
        """
        super().__init__(document)
        
        # 定义高亮格式
        self.format_dict: Dict[str, QTextCharFormat] = {}
        
        # 关键词格式（蓝色）
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#0000FF"))
        keyword_format.setFontWeight(QFont.Weight.Bold)
        
        keyword_list = [
            "定义", "整数", "小数", "文本", "是", "否", "列表", "字典", "集合", "元组", "空值",
            "如果", "那么", "否则", "否则如果",
            "循环", "次", "当", "遍历", "中的", "数字从", "到", "步长为",
            "跳过本次循环", "跳出循环", "无限循环", "循环直到", "成立", "枚举遍历",
            "函数", "返回", "无返回值函数", "调用函数", "匿名函数",
            "导入模块", "从模块导入函数", "递归调用函数",
            "类", "创建对象", "继承类",
            "尝试执行", "捕获错误", "最终执行", "主动抛出错误", "断言", "忽略错误执行",
            "打印", "打印换行", "打印不换行", "输入", "输入整数", "输入小数",
            "格式化文本", "打印到文件", "从文件读取", "清空控制台",
            "类型转换为整数", "类型转换为小数", "类型转换为文本", "类型转换为列表", "获取变量类型",
            "判断是否为空", "判断是否为真", "判断是否在列表中",
            "判断是否大于", "判断是否等于", "判断是否包含",
            "打开文件", "关闭文件", "读取文件行", "写入文件",
            "删除文件", "判断文件是否存在", "创建文件夹", "删除文件夹",
            "获取当前时间", "等待",
            "加法", "减法", "乘法", "除法", "取余", "幂运算", "平方根", "绝对值",
            "逻辑与", "逻辑或",
            "多线程执行", "定时器", "发送网络请求", "解析JSON文本", "生成JSON文本",
            "退出程序", "调试打印",
            "真", "假", "空"
        ]
        
        for keyword in keyword_list:
            self.format_dict[keyword] = keyword_format
        
        # 字符串格式（绿色）
        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#008000"))
        self.format_dict['string'] = string_format
        
        # 注释格式（灰色）
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#808080"))
        comment_format.setFontItalic(True)
        self.format_dict['comment'] = comment_format
        
        # 数字格式（橙色）
        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#FF8000"))
        self.format_dict['number'] = number_format
        
        # 函数名格式（紫色）
        function_format = QTextCharFormat()
        function_format.setForeground(QColor("#800080"))
        self.format_dict['function'] = function_format
        
        # 运算符格式（红色）
        operator_format = QTextCharFormat()
        operator_format.setForeground(QColor("#FF0000"))
        self.format_dict['operator'] = operator_format
    
    def highlightBlock(self, text: str) -> None:
        """高亮文本块
        
        Args:
            text: 文本内容
        """
        # 高亮注释
        comment_matches = re.finditer(r'#[^\n]*', text)
        for match in comment_matches:
            self.setFormat(match.start(), match.end() - match.start(), self.format_dict['comment'])
        
        # 高亮字符串
        string_matches = re.finditer(r'"[^"]*"|\'[^\']*\'', text)
        for match in string_matches:
            self.setFormat(match.start(), match.end() - match.start(), self.format_dict['string'])
        
        # 高亮数字
        number_matches = re.finditer(r'\b\d+\.?\d*\b', text)
        for match in number_matches:
            self.setFormat(match.start(), match.end() - match.start(), self.format_dict['number'])
        
        # 高亮关键词
        for keyword, format in self.format_dict.items():
            if keyword in ['string', 'comment', 'number', 'function', 'operator']:
                continue
            
            start_pos = 0
            while True:
                pos = text.find(keyword, start_pos)
                if pos == -1:
                    break
                
                # 检查是否是完整的词
                prev_char = text[pos - 1] if pos > 0 else ' '
                next_char = text[pos + len(keyword)] if pos + len(keyword) < len(text) else ' '
                
                if not prev_char.isalnum() and not prev_char == '_' and \
                   not next_char.isalnum() and not next_char == '_':
                    self.setFormat(pos, len(keyword), format)
                
                start_pos = pos + 1
        
        # 高亮运算符
        operator_list = ['+', '-', '*', '/', '%', '=', '==', '!=', '>', '<', '>=', '<=']
        for operator in operator_list:
            start_pos = 0
            while True:
                pos = text.find(operator, start_pos)
                if pos == -1:
                    break
                self.setFormat(pos, len(operator), self.format_dict['operator'])
                start_pos = pos + 1


class LineNumberArea(QWidget):
    """行号区域"""
    
    def __init__(self, editor: 'CodeEditor'):
        """初始化行号区域
        
        Args:
            editor: 代码编辑器
        """
        super().__init__(editor)
        self.editor = editor
    
    def sizeHint(self) -> QSize:
        """获取尺寸提示"""
        return QSize(self.editor.line_number_area_width(), 0)
    
    def paintEvent(self, event):
        """绘制事件"""
        self.editor.paint_line_number_area(event)


class CodeEditor(QPlainTextEdit):
    """代码编辑器"""
    
    # 信号
    file_modified = pyqtSignal(bool)
    cursor_position_changed = pyqtSignal(int, int)
    
    def __init__(self, parent=None):
        """初始化代码编辑器
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        
        # 设置字体
        self.font = QFont("Consolas", 12)
        self.font.setStyleHint(QFont.StyleHint.Monospace)
        self.setFont(self.font)
        
        # 设置Tab宽度为4个空格
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(' ') * 4)
        
        # 启用语法高亮
        self.syntax_highlighter = ChineseSyntaxHighlighter(self.document())
        
        # 行号区域
        self.line_number_area = LineNumberArea(self)
        
        # 连接信号
        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.highlight_current_line)
        self.cursorPositionChanged.connect(self.emit_cursor_position)
        self.textChanged.connect(self.on_text_changed)
        
        # 初始化
        self.update_line_number_area_width()
        self.highlight_current_line()
        
        # 自动补全
        self.completer = None
        self.init_completer()
        
        # 快捷键
        self.init_shortcuts()
        
        # 右键菜单
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        
        # 文件状态
        self.file_path = ""
        self.modified = False
    
    def init_completer(self):
        """初始化自动补全"""
        completion_keywords = [
            "定义", "整数", "小数", "文本", "列表", "字典", "集合", "元组",
            "如果", "那么", "否则", "否则如果",
            "循环", "当", "遍历", "无限循环", "循环直到", "枚举遍历",
            "函数", "返回", "无返回值函数",
            "类", "创建对象", "继承类",
            "尝试执行", "捕获错误", "最终执行",
            "打印", "输入", "输入整数", "输入小数",
            "打开文件", "关闭文件", "从文件读取", "打印到文件",
            "获取当前时间", "等待",
            "真", "假", "空"
        ]
        
        self.completer = QCompleter(completion_keywords, self)
        self.completer.setWidget(self)
        self.completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.completer.activated.connect(self.insert_completion)
    
    def init_shortcuts(self):
        """初始化快捷键"""
        # Tab键自动缩进
        indent_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Tab), self)
        indent_shortcut.activated.connect(self.insert_indent)
        
        # Ctrl+/ 注释
        comment_shortcut = QShortcut(QKeySequence("Ctrl+/"), self)
        comment_shortcut.activated.connect(self.toggle_comment)
        
        # Ctrl+D 复制行
        duplicate_line_shortcut = QShortcut(QKeySequence("Ctrl+D"), self)
        duplicate_line_shortcut.activated.connect(self.duplicate_current_line)
        
        # Ctrl+Shift+K 删除行
        delete_line_shortcut = QShortcut(QKeySequence("Ctrl+Shift+K"), self)
        delete_line_shortcut.activated.connect(self.delete_current_line)
        
        # Ctrl+C, Ctrl+V, Ctrl+A 使用默认行为，不需要额外定义
    
    def line_number_area_width(self) -> int:
        """计算行号区域宽度"""
        line_count = max(1, self.blockCount())
        digit_count = len(str(line_count))
        space_count = 3
        return self.fontMetrics().horizontalAdvance('9') * (digit_count + space_count)
    
    def update_line_number_area_width(self):
        """更新行号区域宽度"""
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)
    
    def update_line_number_area(self, rect: QRect, dy: int):
        """更新行号区域"""
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        
        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width()
    
    def resizeEvent(self, event):
        """调整大小事件"""
        super().resizeEvent(event)
        
        cr = self.contentsRect()
        self.line_number_area.setGeometry(QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height()))
    
    def paint_line_number_area(self, event):
        """绘制行号区域"""
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), QColor(240, 240, 240))
        
        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = self.blockBoundingGeometry(block).translated(self.contentOffset()).top()
        bottom = top + self.blockBoundingRect(block).height()
        
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                painter.setPen(QColor(128, 128, 128))
                
                # 当前行号高亮
                if block_number == self.textCursor().blockNumber():
                    painter.setPen(QColor(0, 0, 255))
                    font = painter.font()
                    font.setBold(True)
                    painter.setFont(font)
                else:
                    font = painter.font()
                    font.setBold(False)
                    painter.setFont(font)
                
                painter.drawText(0, int(top), self.line_number_area.width() - 5, self.fontMetrics().height(),
                               Qt.AlignmentFlag.AlignRight, number)
            
            block = block.next()
            top = bottom
            bottom = top + self.blockBoundingRect(block).height()
            block_number += 1
    
    def highlight_current_line(self):
        """高亮当前行"""
        extra_selections = []
        
        if not self.isReadOnly():
            selection = QTextEdit.ExtraSelection()
            
            line_color = QColor(232, 242, 254)
            
            selection.format.setBackground(line_color)
            selection.format.setProperty(QTextCharFormat.Property.FullWidthSelection, True)
            selection.cursor = self.textCursor()
            selection.cursor.clearSelection()
            extra_selections.append(selection)
        
        self.setExtraSelections(extra_selections)
    
    def emit_cursor_position(self):
        """发射光标位置信号"""
        cursor = self.textCursor()
        line_num = cursor.blockNumber() + 1
        column_num = cursor.columnNumber() + 1
        self.cursor_position_changed.emit(line_num, column_num)
    
    def on_text_changed(self):
        """文本改变处理"""
        self.modified = True
        self.file_modified.emit(True)
    
    def insert_indent(self):
        """插入缩进"""
        cursor = self.textCursor()
        cursor.insertText("    ")
    
    def insert_completion(self, completion_text: str):
        """插入补全文本
        
        Args:
            completion_text: 补全的文本
        """
        cursor = self.textCursor()
        cursor.select(QTextCursor.SelectionType.WordUnderCursor)
        cursor.insertText(completion_text)
    
    def keyPressEvent(self, event):
        """键盘按键事件
        
        Args:
            event: 键盘事件
        """
        # 处理 Ctrl 组合键 - 使用默认行为
        if event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            # 让 PyQt 处理标准的 Ctrl 快捷键（复制、粘贴、全选等）
            super().keyPressEvent(event)
            return
        
        # 自动补全
        if event.key() == Qt.Key.Key_Tab:
            # 检查是否需要显示补全
            cursor = self.textCursor()
            cursor.select(QTextCursor.SelectionType.WordUnderCursor)
            current_word = cursor.selectedText()
            
            if current_word:
                self.completer.setCompletionPrefix(current_word)
                if self.completer.completionCount() > 0:
                    self.completer.complete()
                    return
        
        # 回车自动缩进
        if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            cursor = self.textCursor()
            current_line = cursor.block().text()
            indent = ""
            
            # 计算当前行的缩进
            for char in current_line:
                if char == ' ':
                    indent += ' '
                elif char == '\t':
                    indent += '\t'
                else:
                    break
            
            # 如果当前行以冒号结尾，增加缩进
            if current_line.rstrip().endswith(':'):
                indent += "    "
            
            super().keyPressEvent(event)
            cursor.insertText(indent)
            return
        
        # Tab键处理
        if event.key() == Qt.Key.Key_Tab:
            self.insert_indent()
            return
        
        # Backspace处理缩进
        if event.key() == Qt.Key.Key_Backspace:
            cursor = self.textCursor()
            current_line = cursor.block().text()
            column_pos = cursor.columnNumber()
            
            # 如果在行首的缩进区域，删除4个空格
            if column_pos > 0 and column_pos <= len(current_line):
                if current_line[:column_pos].strip() == '':
                    if column_pos >= 4:
                        cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
                        cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor, 4)
                        cursor.removeSelectedText()
                        return
        
        super().keyPressEvent(event)
        
        # 触发自动补全
        cursor = self.textCursor()
        cursor.select(QTextCursor.SelectionType.WordUnderCursor)
        current_word = cursor.selectedText()
        
        if len(current_word) >= 1 and (current_word[0].isalpha() or '\u4e00' <= current_word[0] <= '\u9fff'):
            self.completer.setCompletionPrefix(current_word)
            if self.completer.completionCount() > 0:
                self.completer.complete()
    
    def toggle_comment(self):
        """切换当前行的注释状态"""
        cursor = self.textCursor()
        
        # 获取选中的文本范围
        start_pos = cursor.selectionStart()
        end_pos = cursor.selectionEnd()
        
        cursor.beginEditBlock()
        
        # 遍历选中的每一行
        current_pos = start_pos
        while current_pos <= end_pos:
            cursor.setPosition(current_pos)
            cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
            cursor.movePosition(QTextCursor.MoveOperation.EndOfLine, QTextCursor.MoveMode.KeepAnchor)
            
            line_text = cursor.selectedText()
            
            if line_text.strip().startswith('#'):
                # 取消注释
                comment_pos = line_text.find('#')
                cursor.setPosition(current_pos + comment_pos)
                cursor.deleteChar()
                end_pos -= 1
            else:
                # 添加注释
                cursor.setPosition(current_pos)
                cursor.insertText('#')
                end_pos += 1
            
            current_pos = cursor.block().next().position()
            if current_pos <= end_pos:
                break
        
        cursor.endEditBlock()
    
    def duplicate_current_line(self):
        """复制当前行"""
        cursor = self.textCursor()
        cursor.beginEditBlock()
        cursor.select(QTextCursor.SelectionType.BlockUnderCursor)
        text = cursor.selectedText()
        cursor.movePosition(QTextCursor.MoveOperation.EndOfLine)
        cursor.insertText('\n' + text)
        cursor.endEditBlock()
    
    def delete_current_line(self):
        """删除当前行"""
        cursor = self.textCursor()
        cursor.select(QTextCursor.SelectionType.BlockUnderCursor)
        cursor.removeSelectedText()
        cursor.deleteChar()
    
    def show_context_menu(self, position: QPoint):
        """显示右键菜单
        
        Args:
            position: 鼠标位置
        """
        menu = QMenu(self)
        
        # 添加动作
        undo_action = QAction("撤销", self)
        undo_action.setShortcut("Ctrl+Z")
        undo_action.triggered.connect(self.undo)
        undo_action.setEnabled(self.document().isUndoAvailable())
        menu.addAction(undo_action)
        
        redo_action = QAction("重做", self)
        redo_action.setShortcut("Ctrl+Y")
        redo_action.triggered.connect(self.redo)
        redo_action.setEnabled(self.document().isRedoAvailable())
        menu.addAction(redo_action)
        
        menu.addSeparator()
        
        cut_action = QAction("剪切", self)
        cut_action.setShortcut("Ctrl+X")
        cut_action.triggered.connect(self.cut)
        cut_action.setEnabled(self.textCursor().hasSelection())
        menu.addAction(cut_action)
        
        copy_action = QAction("复制", self)
        copy_action.setShortcut("Ctrl+C")
        copy_action.triggered.connect(self.copy)
        copy_action.setEnabled(self.textCursor().hasSelection())
        menu.addAction(copy_action)
        
        paste_action = QAction("粘贴", self)
        paste_action.setShortcut("Ctrl+V")
        paste_action.triggered.connect(self.paste)
        menu.addAction(paste_action)
        
        menu.addSeparator()
        
        select_all_action = QAction("全选", self)
        select_all_action.setShortcut("Ctrl+A")
        select_all_action.triggered.connect(self.selectAll)
        menu.addAction(select_all_action)
        
        menu.addSeparator()
        
        comment_action = QAction("切换注释", self)
        comment_action.setShortcut("Ctrl+/")
        comment_action.triggered.connect(self.toggle_comment)
        menu.addAction(comment_action)
        
        format_action = QAction("格式化代码", self)
        format_action.triggered.connect(self.format_code)
        menu.addAction(format_action)
        
        menu.exec(self.mapToGlobal(position))
    
    def format_code(self):
        """格式化代码"""
        # 发射格式化信号，由主窗口处理
        pass
    
    def get_code(self) -> str:
        """获取代码内容
        
        Returns:
            代码字符串
        """
        return self.toPlainText()
    
    def set_code(self, code: str):
        """设置代码内容
        
        Args:
            code: 代码字符串
        """
        self.setPlainText(code)
        self.modified = False
        self.file_modified.emit(False)
    
    def is_modified(self) -> bool:
        """检查是否已修改
        
        Returns:
            是否已修改
        """
        return self.modified
    
    def set_file_path(self, path: str):
        """设置文件路径
        
        Args:
            path: 文件路径
        """
        self.file_path = path
    
    def get_file_path(self) -> str:
        """获取文件路径
        
        Returns:
            文件路径
        """
        return self.file_path
    
    def go_to_line(self, line_num: int):
        """跳转到指定行
        
        Args:
            line_num: 行号（从1开始）
        """
        if line_num < 1:
            return
        
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.Start)
        
        for _ in range(line_num - 1):
            cursor.movePosition(QTextCursor.MoveOperation.Down)
        
        self.setTextCursor(cursor)
        self.setFocus()
    
    def get_current_line_num(self) -> int:
        """获取当前行号
        
        Returns:
            当前行号（从1开始）
        """
        return self.textCursor().blockNumber() + 1
    
    def get_current_column_num(self) -> int:
        """获取当前列号
        
        Returns:
            当前列号（从1开始）
        """
        return self.textCursor().columnNumber() + 1


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    
    editor = CodeEditor()
    editor.setWindowTitle("说人话AI编程 - 代码编辑器")
    editor.resize(800, 600)
    editor.show()
    
    # 测试代码
    test_code = '''# 说人话AI编程 - 测试代码

定义 变量 = 10
整数 数字 = 5
文本 消息 = "你好，世界！"

如果 数字 > 3 那么:
    打印("数字大于3")
否则:
    打印("数字不大于3")

循环 5 次:
    打印("循环中")

函数 计算和(参数1, 参数2):
    返回 参数1 + 参数2
'''
    editor.set_code(test_code)
    
    sys.exit(app.exec())
