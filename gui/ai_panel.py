# -*- coding: utf-8 -*-
"""
说人话AI编程 - AI助手面板
提供代码解释、修复、生成、优化等AI功能
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, 
    QPushButton, QLabel, QComboBox, QGroupBox,
    QSplitter, QProgressBar, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread, QObject
from PyQt6.QtGui import QFont
from typing import Optional, Callable
import sys
import os
import httpx
from zai import ZhipuAiClient

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class AITaskThread(QThread):
    """AI任务线程"""
    
    finished_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)
    
    def __init__(self, task_func: Callable, *args):
        """初始化任务线程
        
        Args:
            task_func: 任务函数
            args: 任务参数
        """
        super().__init__()
        self.task_func = task_func
        self.args = args
    
    def run(self):
        """执行任务"""
        try:
            result = self.task_func(*self.args)
            self.finished_signal.emit(result)
        except Exception as e:
            self.error_signal.emit(str(e))


class AIPanel(QWidget):
    """AI助手面板"""
    
    # 信号
    code_inserted = pyqtSignal(str)
    
    def __init__(self, parent=None, api_key=None):
        """初始化AI面板
        
        Args:
            parent: 父窗口
            api_key: 智谱API密钥
        """
        super().__init__(parent)
        
        # 初始化智谱AI客户端
        self.api_key = api_key
        self.client = None
        # 延迟初始化客户端，在需要时才初始化
        
        # 当前代码
        self.current_code = ""
        
        # 任务线程
        self.current_task = None
        
        # 对话历史
        self.conversation = [
            {"role": "system", "content": "你是一个专业的中文编程语言助手，专门帮助用户使用\"说人话AI编程\"语言编写代码。\n\n重要规则：\n1. 对于代码解释任务，输出文本解释，不需要输出代码\n2. 对于代码修复、生成和优化任务，必须只输出符合\"说人话AI编程\"语法的代码\n3. 使用中文关键词，如：定义、如果、那么、否则、循环、函数、返回等\n4. 使用4个空格作为缩进\n5. 不需要使用结束符\n6. 所有输出必须是中文\n7. 不要输出Python代码，只输出说人话AI编程代码\n\n关键词对照表：\n- 变量定义：定义 变量名 = 值\n- 条件判断：如果 条件 那么: ... 否则: ...\n- 循环：循环 N 次: / 当 条件 循环: / 遍历 列表 中的 元素:\n- 函数：函数 函数名(参数): ... 返回 值\n- 打印：打印(内容)\n- 输入：输入(\"提示\")"}
        ]
        
        self.init_ui()
    
    def init_client(self):
        """初始化智谱AI客户端"""
        try:
            # 创建一个禁用SSL验证的HTTP客户端
            http_client = httpx.Client(verify=False)
            
            # 初始化ZhipuAiClient客户端
            self.client = ZhipuAiClient(api_key=self.api_key, http_client=http_client)
            print("智谱AI客户端初始化成功")
        except Exception as e:
            print(f"初始化智谱AI客户端失败: {str(e)}")
            self.client = None
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # 标题栏
        title_bar = QWidget()
        title_layout = QHBoxLayout(title_bar)
        title_layout.setContentsMargins(0, 0, 0, 0)
        
        title = QLabel("🤖 AI助手")
        title.setStyleSheet("font-weight: bold; font-size: 14px;")
        title_layout.addWidget(title)
        
        title_layout.addStretch()
        
        layout.addWidget(title_bar)
        
        # 功能按钮区
        func_widget = QWidget()
        func_layout = QHBoxLayout(func_widget)
        func_layout.setContentsMargins(0, 0, 0, 0)
        func_layout.setSpacing(5)
        
        # 代码解释按钮
        self.explain_btn = QPushButton("📝 代码解释")
        self.explain_btn.setFixedHeight(32)
        self.explain_btn.clicked.connect(self.explain_code)
        func_layout.addWidget(self.explain_btn)
        
        # 代码修复按钮
        self.fix_btn = QPushButton("🔧 代码修复")
        self.fix_btn.setFixedHeight(32)
        self.fix_btn.clicked.connect(self.fix_code)
        func_layout.addWidget(self.fix_btn)
        
        # 代码生成按钮
        self.generate_btn = QPushButton("✨ 代码生成")
        self.generate_btn.setFixedHeight(32)
        self.generate_btn.clicked.connect(self.generate_code)
        func_layout.addWidget(self.generate_btn)
        
        # 代码优化按钮
        self.optimize_btn = QPushButton("🚀 代码优化")
        self.optimize_btn.setFixedHeight(32)
        self.optimize_btn.clicked.connect(self.optimize_code)
        func_layout.addWidget(self.optimize_btn)
        
        layout.addWidget(func_widget)
        
        # 对话显示区（扩大高度）
        result_group = QGroupBox("💬 对话历史")
        result_layout = QVBoxLayout(result_group)
        
        self.result_display = QTextEdit()
        self.result_display.setReadOnly(True)
        self.result_display.setFont(QFont("Microsoft YaHei", 10))
        self.result_display.setPlaceholderText("AI对话将显示在这里...")
        # 设置对话样式，区分用户和AI消息
        self.result_display.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        result_layout.addWidget(self.result_display)
        
        # 操作按钮
        action_layout = QHBoxLayout()
        
        self.insert_code_btn = QPushButton("插入代码到编辑器")
        self.insert_code_btn.setFixedHeight(28)
        self.insert_code_btn.clicked.connect(self.insert_code)
        self.insert_code_btn.setEnabled(False)
        action_layout.addWidget(self.insert_code_btn)
        
        action_layout.addStretch()
        
        self.copy_result_btn = QPushButton("复制结果")
        self.copy_result_btn.setFixedHeight(28)
        self.copy_result_btn.clicked.connect(self.copy_result)
        action_layout.addWidget(self.copy_result_btn)
        
        self.clear_result_btn = QPushButton("清空")
        self.clear_result_btn.setFixedHeight(28)
        self.clear_result_btn.clicked.connect(self.clear_result)
        action_layout.addWidget(self.clear_result_btn)
        
        result_layout.addLayout(action_layout)
        
        layout.addWidget(result_group, 1)  # 占据剩余空间
        
        # 输入区域
        input_group = QGroupBox("💭 发送消息")
        input_layout = QVBoxLayout(input_group)
        
        # 需求输入框
        self.req_input = QTextEdit()
        self.req_input.setPlaceholderText("请输入你的需求或问题...\n例如：请生成一个计算阶乘的代码")
        self.req_input.setMaximumHeight(80)
        self.req_input.setFont(QFont("Microsoft YaHei", 10))
        input_layout.addWidget(self.req_input)
        
        # 发送按钮
        send_layout = QHBoxLayout()
        send_btn = QPushButton("发送")
        send_btn.setFixedHeight(32)
        send_btn.clicked.connect(self.send_message)
        send_layout.addWidget(send_btn)
        input_layout.addLayout(send_layout)
        
        layout.addWidget(input_group)
        
        # 等待动画
        self.waiting_widget = QWidget()
        waiting_layout = QHBoxLayout(self.waiting_widget)
        waiting_layout.setContentsMargins(0, 0, 0, 0)
        
        self.waiting_label = QLabel("AI正在思考...")
        self.waiting_label.setStyleSheet("color: #666; font-size: 11px;")
        waiting_layout.addWidget(self.waiting_label)
        
        # 旋转动画
        self.spinner = QLabel("🔄")
        self.spinner.setStyleSheet("font-size: 12px;")
        waiting_layout.addWidget(self.spinner)
        
        self.waiting_widget.setVisible(False)
        layout.addWidget(self.waiting_widget)
        
        # 状态标签
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(self.status_label)
    

    
    def set_code(self, code: str):
        """设置当前代码
        
        Args:
            code: 代码字符串
        """
        self.current_code = code
    
    def execute_task(self, prompt: str):
        """执行AI任务
        
        Args:
            prompt: 提示词
        """
        if self.current_task and self.current_task.isRunning():
            QMessageBox.warning(self, "提示", "请等待当前任务完成")
            return
        
        self.set_busy()
        
        # 添加用户消息到对话历史
        self.conversation.append({"role": "user", "content": prompt})
        
        # 构建对话显示内容，包含用户消息
        conversation_text = ""
        for msg in self.conversation[1:]:  # 跳过系统消息
            if msg["role"] == "user":
                conversation_text += f"👤 用户:\n{msg['content']}\n\n"
            else:
                conversation_text += f"🤖 AI:\n{msg['content']}\n\n"
        
        self.result_display.setText(conversation_text)
        
        # 执行任务
        self.current_task = AITaskThread(self.generate_response, prompt)
        self.current_task.finished_signal.connect(self.task_finished)
        self.current_task.error_signal.connect(self.task_error)
        self.current_task.start()
    
    def generate_response(self, prompt: str) -> str:
        """生成AI回复
        
        Args:
            prompt: 提示词
            
        Returns:
            AI回复
        """
        if not self.client:
            # 初始化客户端
            self.init_client()
            if not self.client:
                return "错误：智谱AI客户端初始化失败"
        
        try:
            # 发送请求到智谱API
            response = self.client.chat.completions.create(
                model="glm-4.5-flash",
                messages=self.conversation,
                temperature=0.7,
                max_tokens=2048
            )
            
            # 获取AI回复
            ai_response = response.choices[0].message.content
            return ai_response
        except Exception as e:
            return f"错误：{str(e)}"
    

    
    def task_finished(self, result: str):
        """任务完成处理
        
        Args:
            result: 任务结果
        """
        self.set_ready()
        
        # 添加AI回复到对话历史
        self.conversation.append({"role": "assistant", "content": result})
        
        # 构建对话显示内容，跳过系统消息
        conversation_text = ""
        for msg in self.conversation[1:]:  # 跳过系统消息
            if msg["role"] == "user":
                conversation_text += f"👤 用户:\n{msg['content']}\n\n"
            else:
                conversation_text += f"🤖 AI:\n{msg['content']}\n\n"
        
        self.result_display.setText(conversation_text)
        self.insert_code_btn.setEnabled(True)
        # 滚动到底部
        self.result_display.verticalScrollBar().setValue(self.result_display.verticalScrollBar().maximum())
    
    def task_error(self, error: str):
        """任务错误处理
        
        Args:
            error: 错误信息
        """
        self.set_ready()
        self.result_display.setText(f"❌ 发生错误: {error}")
        self.insert_code_btn.setEnabled(False)
    
    def set_busy(self):
        """设置忙碌状态"""
        self.waiting_widget.setVisible(True)
        self.explain_btn.setEnabled(False)
        self.fix_btn.setEnabled(False)
        self.generate_btn.setEnabled(False)
        self.optimize_btn.setEnabled(False)
        self.status_label.setText("AI正在处理...")
        self.status_label.setStyleSheet("color: #FF6B6B; font-size: 11px;")
    
    def set_ready(self):
        """设置就绪状态"""
        self.waiting_widget.setVisible(False)
        self.explain_btn.setEnabled(True)
        self.fix_btn.setEnabled(True)
        self.generate_btn.setEnabled(True)
        self.optimize_btn.setEnabled(True)
        self.status_label.setText("就绪")
        self.status_label.setStyleSheet("color: #6BCB77; font-size: 11px;")
    
    def explain_code(self):
        """执行代码解释"""
        if not self.current_code.strip():
            QMessageBox.warning(self, "提示", "请先输入代码")
            return
        
        prompt = f"请解释以下代码：\n{self.current_code}"
        self.execute_task(prompt)
    
    def fix_code(self):
        """执行代码修复"""
        if not self.current_code.strip():
            QMessageBox.warning(self, "提示", "请先输入代码")
            return
        
        prompt = f"请修复以下代码：\n{self.current_code}"
        self.execute_task(prompt)
    
    def generate_code(self):
        """执行代码生成"""
        req_text = self.req_input.toPlainText().strip()
        if not req_text:
            QMessageBox.warning(self, "提示", "请先输入需求描述")
            return
        
        prompt = f"请根据以下需求生成代码：\n{req_text}"
        self.execute_task(prompt)
    
    def optimize_code(self):
        """执行代码优化"""
        if not self.current_code.strip():
            QMessageBox.warning(self, "提示", "请先输入代码")
            return
        
        prompt = f"请优化以下代码：\n{self.current_code}"
        self.execute_task(prompt)
    
    def insert_code(self):
        """插入代码到编辑器"""
        text = self.result_display.toPlainText()
        
        # 提取代码块
        code_blocks = []
        in_code_block = False
        current_block = []
        
        for line in text.split('\n'):
            if '```' in line:
                if in_code_block:
                    code_blocks.append('\n'.join(current_block))
                    current_block = []
                in_code_block = not in_code_block
            elif in_code_block:
                current_block.append(line)
        
        if code_blocks:
            self.code_inserted.emit(code_blocks[0])
        else:
            self.code_inserted.emit(text)
    
    def copy_result(self):
        """复制结果"""
        self.result_display.selectAll()
        self.result_display.copy()
        self.status_label.setText("已复制到剪贴板")
    
    def clear_result(self):
        """清空结果"""
        self.result_display.clear()
        self.insert_code_btn.setEnabled(False)
    
    def send_message(self):
        """发送消息"""
        req_text = self.req_input.toPlainText().strip()
        if not req_text:
            QMessageBox.warning(self, "提示", "请先输入消息内容")
            return
        
        prompt = req_text
        self.execute_task(prompt)
        # 清空输入框
        self.req_input.clear()
    



if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    
    panel = AIPanel()
    panel.setWindowTitle("说人话AI编程 - AI助手面板")
    panel.resize(500, 600)
    panel.show()
    
    # 测试
    panel.set_code('''定义 变量 = 10
如果 变量 > 5 那么:
    打印("大于5")
''')
    
    sys.exit(app.exec())
