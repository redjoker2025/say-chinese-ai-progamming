# -*- coding: utf-8 -*-
"""
说人话AI编程 - 词法分析器
负责将源代码转换为Token序列，支持中文关键词和标识符
"""

from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional, Tuple
import re


class TokenType(Enum):
    """词法单元类型枚举"""
    
    # 基础类型
    整数 = auto()
    小数 = auto()
    文本 = auto()
    布尔值 = auto()
    空值 = auto()
    
    # 标识符和字面量
    标识符 = auto()
    整数字面量 = auto()
    小数字面量 = auto()
    字符串字面量 = auto()
    
    # 关键词 - 变量定义
    定义 = auto()
    整数关键词 = auto()
    小数关键词 = auto()
    文本关键词 = auto()
    是关键词 = auto()
    否关键词 = auto()
    列表关键词 = auto()
    字典关键词 = auto()
    集合关键词 = auto()
    元组关键词 = auto()
    空值关键词 = auto()
    
    # 关键词 - 类型转换
    类型转换为整数 = auto()
    类型转换为小数 = auto()
    类型转换为文本 = auto()
    类型转换为列表 = auto()
    获取变量类型 = auto()
    
    # 关键词 - 输入输出
    打印 = auto()
    打印换行 = auto()
    打印不换行 = auto()
    输入 = auto()
    输入整数 = auto()
    输入小数 = auto()
    格式化文本 = auto()
    打印到文件 = auto()
    从文件读取 = auto()
    清空控制台 = auto()
    
    # 关键词 - 条件判断
    如果 = auto()
    那么 = auto()
    否则 = auto()
    否则如果 = auto()
    判断是否为空 = auto()
    判断是否为真 = auto()
    判断是否在列表中 = auto()
    判断是否大于 = auto()
    判断是否等于 = auto()
    判断是否包含 = auto()
    
    # 关键词 - 循环
    循环 = auto()
    次 = auto()
    当 = auto()
    遍历 = auto()
    中的 = auto()
    数字从 = auto()
    到 = auto()
    步长为 = auto()
    跳过本次循环 = auto()
    跳出循环 = auto()
    无限循环 = auto()
    循环直到 = auto()
    成立 = auto()
    枚举遍历 = auto()
    
    # 关键词 - 函数
    函数 = auto()
    返回 = auto()
    无返回值函数 = auto()
    调用函数 = auto()
    匿名函数 = auto()
    导入模块 = auto()
    从模块导入函数 = auto()
    递归调用函数 = auto()
    
    # 关键词 - 类
    类 = auto()
    创建对象 = auto()
    继承类 = auto()
    
    # 关键词 - 异常处理
    尝试执行 = auto()
    捕获错误 = auto()
    最终执行 = auto()
    主动抛出错误 = auto()
    断言 = auto()
    忽略错误执行 = auto()
    
    # 关键词 - 文件操作
    打开文件 = auto()
    关闭文件 = auto()
    读取文件行 = auto()
    写入文件 = auto()
    删除文件 = auto()
    判断文件是否存在 = auto()
    创建文件夹 = auto()
    删除文件夹 = auto()
    获取当前时间 = auto()
    等待 = auto()
    
    # 关键词 - 数学运算
    加法 = auto()
    减法 = auto()
    乘法 = auto()
    除法 = auto()
    取余 = auto()
    幂运算 = auto()
    平方根 = auto()
    绝对值 = auto()
    
    # 关键词 - 逻辑运算
    逻辑与 = auto()
    逻辑或 = auto()
    逻辑非 = auto()
    
    # 关键词 - 高级功能
    多线程执行 = auto()
    定时器 = auto()
    发送网络请求 = auto()
    解析JSON文本 = auto()
    生成JSON文本 = auto()
    退出程序 = auto()
    调试打印 = auto()
    
    # 运算符
    加号 = auto()
    减号 = auto()
    乘号 = auto()
    除号 = auto()
    取余号 = auto()
    幂号 = auto()
    
    # 比较运算符
    等于 = auto()
    不等于 = auto()
    大于 = auto()
    小于 = auto()
    大于等于 = auto()
    小于等于 = auto()
    
    # 赋值运算符
    赋值 = auto()
    加等于 = auto()
    减等于 = auto()
    乘等于 = auto()
    除等于 = auto()
    
    # 逻辑运算符
    与 = auto()
    或 = auto()
    非 = auto()
    
    # 分隔符
    左括号 = auto()
    右括号 = auto()
    左方括号 = auto()
    右方括号 = auto()
    左花括号 = auto()
    右花括号 = auto()
    逗号 = auto()
    冒号 = auto()
    点号 = auto()
    分号 = auto()
    
    # 特殊
    换行 = auto()
    缩进 = auto()
    取消缩进 = auto()
    文件结束 = auto()
    注释 = auto()
    
    # 布尔字面量
    真 = auto()
    假 = auto()


@dataclass
class Token:
    """词法单元"""
    类型: TokenType
    值: str
    行号: int
    列号: int
    
    def __repr__(self):
        return f"Token({self.类型.name}, '{self.值}', 行{self.行号}:列{self.列号})"


class LexerError(Exception):
    """词法分析错误"""
    def __init__(self, message: str, line: int, column: int, suggestion: str = ""):
        self.message = message
        self.line = line
        self.column = column
        self.suggestion = suggestion
        super().__init__(f"第{line}行第{column}列: {message}\n修复建议: {suggestion}" if suggestion else f"第{line}行第{column}列: {message}")


class Lexer:
    """词法分析器"""
    
    # 中文关键词映射表（支持多种同义词）
    关键词映射 = {
        # 变量定义 - 支持多种写法
        "定义": TokenType.定义,
        "变量": TokenType.定义,  # 新增：更简洁的写法
        "设": TokenType.定义,     # 新增：更口语化
        "整数": TokenType.整数关键词,
        "小数": TokenType.小数关键词,
        "文本": TokenType.文本关键词,
        "字符串": TokenType.文本关键词,  # 新增：同义词
        "是": TokenType.是关键词,
        "否": TokenType.否关键词,
        "列表": TokenType.列表关键词,
        "数组": TokenType.列表关键词,  # 新增：同义词
        "字典": TokenType.字典关键词,
        "集合": TokenType.集合关键词,
        "元组": TokenType.元组关键词,
        "空值": TokenType.空值关键词,
        "空": TokenType.空值关键词,  # 新增：更简洁
        
        # 类型转换
        "类型转换为整数": TokenType.类型转换为整数,
        "类型转换为小数": TokenType.类型转换为小数,
        "类型转换为文本": TokenType.类型转换为文本,
        "类型转换为列表": TokenType.类型转换为列表,
        "获取变量类型": TokenType.获取变量类型,
        
        # 输入输出
        "打印": TokenType.打印,
        "打印换行": TokenType.打印换行,
        "打印不换行": TokenType.打印不换行,
        "输入": TokenType.输入,
        "输入整数": TokenType.输入整数,
        "输入小数": TokenType.输入小数,
        "格式化文本": TokenType.格式化文本,
        "打印到文件": TokenType.打印到文件,
        "从文件读取": TokenType.从文件读取,
        "清空控制台": TokenType.清空控制台,
        
        # 条件判断 - 更简洁，去掉"那么"
        "如果": TokenType.如果,
        "那么": TokenType.那么,  # 保持向后兼容
        "否则": TokenType.否则,
        "不然": TokenType.否则,  # 新增：同义词
        "否则如果": TokenType.否则如果,
        "又如果": TokenType.否则如果,  # 新增：同义词
        "判断是否为空": TokenType.判断是否为空,
        "判断是否为真": TokenType.判断是否为真,
        "判断是否在列表中": TokenType.判断是否在列表中,
        "判断是否大于": TokenType.判断是否大于,
        "判断是否等于": TokenType.判断是否等于,
        "判断是否包含": TokenType.判断是否包含,
        
        # 循环 - 更简洁自然
        "循环": TokenType.循环,
        "次": TokenType.次,  # 保持向后兼容
        "重复": TokenType.循环,  # 新增：同义词
        "当": TokenType.当,
        "只要": TokenType.当,  # 新增：同义词
        "遍历": TokenType.遍历,
        "对于": TokenType.遍历,  # 新增：更像 Python 的 for
        "每个": TokenType.遍历,  # 新增：同义词
        "中的": TokenType.中的,
        "在": TokenType.中的,  # 新增：更简洁
        "数字从": TokenType.数字从,
        "从": TokenType.数字从,  # 新增：更简洁
        "到": TokenType.到,
        "至": TokenType.到,  # 新增：同义词
        "步长为": TokenType.步长为,
        "跳过本次循环": TokenType.跳过本次循环,
        "继续": TokenType.跳过本次循环,  # 新增：更简洁
        "跳出循环": TokenType.跳出循环,
        "停止": TokenType.跳出循环,  # 新增：更简洁
        "中断": TokenType.跳出循环,  # 新增：同义词
        "无限循环": TokenType.无限循环,
        "循环直到": TokenType.循环直到,
        "成立": TokenType.成立,
        "枚举遍历": TokenType.枚举遍历,
        "枚举": TokenType.枚举遍历,  # 新增：更简洁
        
        # 函数 - 更简洁
        "函数": TokenType.函数,
        "方法": TokenType.函数,  # 新增：同义词
        "返回": TokenType.返回,
        "无返回值函数": TokenType.无返回值函数,
        "过程": TokenType.无返回值函数,  # 新增：同义词
        "调用函数": TokenType.调用函数,
        "匿名函数": TokenType.匿名函数,
        "导入模块": TokenType.导入模块,
        "导入": TokenType.导入模块,  # 新增：更简洁
        "从模块导入函数": TokenType.从模块导入函数,
        "从": TokenType.从模块导入函数,  # 新增：更简洁
        "递归调用函数": TokenType.递归调用函数,
        
        # 类
        "类": TokenType.类,
        "创建对象": TokenType.创建对象,
        "继承类": TokenType.继承类,
        
        # 异常处理
        "尝试执行": TokenType.尝试执行,
        "捕获错误": TokenType.捕获错误,
        "最终执行": TokenType.最终执行,
        "主动抛出错误": TokenType.主动抛出错误,
        "断言": TokenType.断言,
        "忽略错误执行": TokenType.忽略错误执行,
        
        # 文件操作
        "打开文件": TokenType.打开文件,
        "关闭文件": TokenType.关闭文件,
        "读取文件行": TokenType.读取文件行,
        "写入文件": TokenType.写入文件,
        "删除文件": TokenType.删除文件,
        "判断文件是否存在": TokenType.判断文件是否存在,
        "创建文件夹": TokenType.创建文件夹,
        "删除文件夹": TokenType.删除文件夹,
        "获取当前时间": TokenType.获取当前时间,
        "等待": TokenType.等待,
        
        # 数学运算
        "加法": TokenType.加法,
        "减法": TokenType.减法,
        "乘法": TokenType.乘法,
        "除法": TokenType.除法,
        "取余": TokenType.取余,
        "幂运算": TokenType.幂运算,
        "平方根": TokenType.平方根,
        "绝对值": TokenType.绝对值,
        
        # 逻辑运算
        "逻辑与": TokenType.逻辑与,
        "逻辑或": TokenType.逻辑或,
        
        # 高级功能
        "多线程执行": TokenType.多线程执行,
        "定时器": TokenType.定时器,
        "发送网络请求": TokenType.发送网络请求,
        "解析JSON文本": TokenType.解析JSON文本,
        "生成JSON文本": TokenType.生成JSON文本,
        "退出程序": TokenType.退出程序,
        "调试打印": TokenType.调试打印,
        
        # 布尔值
        "真": TokenType.真,
        "假": TokenType.假,
        "空": TokenType.空值,
    }
    
    def __init__(self, source_code: str):
        """初始化词法分析器
        
        Args:
            source_code: 源代码字符串
        """
        self.source_code = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []
        self.indent_stack = [0]  # 缩进栈
        self.pending_dedents = 0  # 待处理的取消缩进数量
        
    def 当前字符(self) -> Optional[str]:
        """获取当前字符"""
        if self.pos >= len(self.source_code):
            return None
        return self.source_code[self.pos]
    
    def 下一个字符(self) -> Optional[str]:
        """获取下一个字符"""
        if self.pos + 1 >= len(self.source_code):
            return None
        return self.source_code[self.pos + 1]
    
    def 前进(self) -> None:
        """前进一个字符"""
        if self.pos < len(self.source_code):
            if self.source_code[self.pos] == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
            self.pos += 1
    
    def 跳过空白字符(self) -> None:
        """跳过空白字符（不包括换行）"""
        while self.当前字符() and self.当前字符() in ' \t\r':
            self.前进()
    
    def 跳过注释(self) -> None:
        """跳过注释"""
        if self.当前字符() == '#':
            while self.当前字符() and self.当前字符() != '\n':
                self.前进()
    
    def 读取字符串(self, quote: str) -> Token:
        """读取字符串字面量"""
        start_line = self.line
        start_column = self.column
        self.前进()  # 跳过开始的引号
        
        value = ""
        while self.当前字符() and self.当前字符() != quote:
            if self.当前字符() == '\\':
                self.前进()
                if self.当前字符() == 'n':
                    value += '\n'
                elif self.当前字符() == 't':
                    value += '\t'
                elif self.当前字符() == '\\':
                    value += '\\'
                elif self.当前字符() == quote:
                    value += quote
                else:
                    value += self.当前字符()
                self.前进()
            else:
                value += self.当前字符()
                self.前进()
        
        if not self.当前字符():
            raise LexerError(
                "字符串未闭合，缺少结束引号",
                start_line, start_column,
                "请检查字符串是否缺少结束引号 \" 或 '"
            )
        
        self.前进()  # 跳过结束的引号
        return Token(TokenType.字符串字面量, value, start_line, start_column)
    
    def 读取数字(self) -> Token:
        """读取数字字面量"""
        start_line = self.line
        start_column = self.column
        value = ""
        is_float = False
        
        while self.当前字符() and (self.当前字符().isdigit() or self.当前字符() == '.'):
            if self.当前字符() == '.':
                if is_float:
                    break
                is_float = True
            value += self.当前字符()
            self.前进()
        
        if is_float:
            return Token(TokenType.小数字面量, value, start_line, start_column)
        return Token(TokenType.整数字面量, value, start_line, start_column)
    
    def 读取标识符或关键词(self) -> Token:
        """读取标识符或关键词"""
        start_line = self.line
        start_column = self.column
        value = ""
        
        # 支持中文字符
        while self.当前字符() and (self.当前字符().isalnum() or 
                                      '\u4e00' <= self.当前字符() <= '\u9fff' or
                                      self.当前字符() == '_'):
            value += self.当前字符()
            self.前进()
        
        # 检查是否为关键词
        if value in self.关键词映射:
            return Token(self.关键词映射[value], value, start_line, start_column)
        
        return Token(TokenType.标识符, value, start_line, start_column)
    
    def 计算缩进(self) -> int:
        """计算当前行的缩进级别"""
        indent = 0
        pos = self.pos
        while pos < len(self.source_code) and self.source_code[pos] in ' \t':
            if self.source_code[pos] == '\t':
                indent += 4
            else:
                indent += 1
            pos += 1
        return indent
    
    def 处理缩进(self, indent: int) -> List[Token]:
        """处理缩进"""
        tokens = []
        
        if indent > self.indent_stack[-1]:
            self.indent_stack.append(indent)
            tokens.append(Token(TokenType.缩进, "    " * (len(self.indent_stack) - 1), self.line, 1))
        elif indent < self.indent_stack[-1]:
            while self.indent_stack and indent < self.indent_stack[-1]:
                self.indent_stack.pop()
                tokens.append(Token(TokenType.取消缩进, "", self.line, 1))
        
        return tokens
    
    def 分析(self) -> List[Token]:
        """执行词法分析
        
        Returns:
            Token列表
        """
        while self.pos < len(self.source_code):
            # 处理行首缩进
            if self.column == 1:
                indent = self.计算缩进()
                self.pos += indent
                self.column += indent
                
                # 跳过空行和注释行
                self.跳过空白字符()
                self.跳过注释()
                
                if self.当前字符() == '\n':
                    self.前进()
                    continue
                
                if self.当前字符() is None:
                    break
                
                # 处理缩进变化
                indent_tokens = self.处理缩进(indent)
                self.tokens.extend(indent_tokens)
            
            char = self.当前字符()
            
            # 跳过空白字符
            if char in ' \t\r':
                self.跳过空白字符()
                continue
            
            # 跳过注释
            if char == '#':
                self.跳过注释()
                continue
            
            # 换行
            if char == '\n':
                self.tokens.append(Token(TokenType.换行, "\\n", self.line, self.column))
                self.前进()
                continue
            
            # 字符串
            if char in '"\'':
                self.tokens.append(self.读取字符串(char))
                continue
            
            # 数字
            if char.isdigit():
                self.tokens.append(self.读取数字())
                continue
            
            # 标识符或关键词（支持中文）
            if char.isalpha() or '\u4e00' <= char <= '\u9fff' or char == '_':
                self.tokens.append(self.读取标识符或关键词())
                continue
            
            # 运算符和分隔符
            if char == '+':
                if self.下一个字符() == '=':
                    self.tokens.append(Token(TokenType.加等于, "+=", self.line, self.column))
                    self.前进()
                    self.前进()
                else:
                    self.tokens.append(Token(TokenType.加号, "+", self.line, self.column))
                    self.前进()
            elif char == '-':
                if self.下一个字符() == '=':
                    self.tokens.append(Token(TokenType.减等于, "-=", self.line, self.column))
                    self.前进()
                    self.前进()
                else:
                    self.tokens.append(Token(TokenType.减号, "-", self.line, self.column))
                    self.前进()
            elif char == '*':
                if self.下一个字符() == '=':
                    self.tokens.append(Token(TokenType.乘等于, "*=", self.line, self.column))
                    self.前进()
                    self.前进()
                elif self.下一个字符() == '*':
                    self.tokens.append(Token(TokenType.幂号, "**", self.line, self.column))
                    self.前进()
                    self.前进()
                else:
                    self.tokens.append(Token(TokenType.乘号, "*", self.line, self.column))
                    self.前进()
            elif char == '/':
                if self.下一个字符() == '=':
                    self.tokens.append(Token(TokenType.除等于, "/=", self.line, self.column))
                    self.前进()
                    self.前进()
                else:
                    self.tokens.append(Token(TokenType.除号, "/", self.line, self.column))
                    self.前进()
            elif char == '%':
                self.tokens.append(Token(TokenType.取余号, "%", self.line, self.column))
                self.前进()
            elif char == '=':
                if self.下一个字符() == '=':
                    self.tokens.append(Token(TokenType.等于, "==", self.line, self.column))
                    self.前进()
                    self.前进()
                else:
                    self.tokens.append(Token(TokenType.赋值, "=", self.line, self.column))
                    self.前进()
            elif char == '!':
                if self.下一个字符() == '=':
                    self.tokens.append(Token(TokenType.不等于, "!=", self.line, self.column))
                    self.前进()
                    self.前进()
                else:
                    raise LexerError(
                        f"无法识别的字符: {char}",
                        self.line, self.column,
                        "请检查是否拼写错误，或使用了不支持的字符"
                    )
            elif char == '>':
                if self.下一个字符() == '=':
                    self.tokens.append(Token(TokenType.大于等于, ">=", self.line, self.column))
                    self.前进()
                    self.前进()
                else:
                    self.tokens.append(Token(TokenType.大于, ">", self.line, self.column))
                    self.前进()
            elif char == '<':
                if self.下一个字符() == '=':
                    self.tokens.append(Token(TokenType.小于等于, "<=", self.line, self.column))
                    self.前进()
                    self.前进()
                else:
                    self.tokens.append(Token(TokenType.小于, "<", self.line, self.column))
                    self.前进()
            elif char == '(':
                self.tokens.append(Token(TokenType.左括号, "(", self.line, self.column))
                self.前进()
            elif char == ')':
                self.tokens.append(Token(TokenType.右括号, ")", self.line, self.column))
                self.前进()
            elif char == '[':
                self.tokens.append(Token(TokenType.左方括号, "[", self.line, self.column))
                self.前进()
            elif char == ']':
                self.tokens.append(Token(TokenType.右方括号, "]", self.line, self.column))
                self.前进()
            elif char == '{':
                self.tokens.append(Token(TokenType.左花括号, "{", self.line, self.column))
                self.前进()
            elif char == '}':
                self.tokens.append(Token(TokenType.右花括号, "}", self.line, self.column))
                self.前进()
            elif char == ',':
                self.tokens.append(Token(TokenType.逗号, ",", self.line, self.column))
                self.前进()
            elif char == ':':
                self.tokens.append(Token(TokenType.冒号, ":", self.line, self.column))
                self.前进()
            elif char == '.':
                self.tokens.append(Token(TokenType.点号, ".", self.line, self.column))
                self.前进()
            elif char == ';':
                self.tokens.append(Token(TokenType.分号, ";", self.line, self.column))
                self.前进()
            else:
                raise LexerError(
                    f"无法识别的字符: {char}",
                    self.line, self.column,
                    "请检查是否使用了不支持的字符或符号"
                )
        
        # 处理文件末尾的缩进
        while len(self.indent_stack) > 1:
            self.indent_stack.pop()
            self.tokens.append(Token(TokenType.取消缩进, "", self.line, self.column))
        
        self.tokens.append(Token(TokenType.文件结束, "", self.line, self.column))
        return self.tokens
    
    def 获取中文错误信息(self, error_type: str, line: int, column: int, **kwargs) -> str:
        """获取中文错误信息
        
        Args:
            error_type: 错误类型
            line: 行号
            column: 列号
            **kwargs: 其他参数
            
        Returns:
            中文错误信息
        """
        错误信息 = {
            "未闭合字符串": f"第{line}行第{column}列: 字符串未闭合，缺少结束引号\n修复建议: 请检查字符串是否缺少结束引号 \" 或 '",
            "无效字符": f"第{line}行第{column}列: 包含无效字符\n修复建议: 请检查是否使用了不支持的字符或符号",
            "缩进错误": f"第{line}行: 缩进不一致\n修复建议: 请确保使用4个空格作为缩进单位",
        }
        return 错误信息.get(error_type, f"第{line}行第{column}列: 未知错误")


def 词法分析(source_code: str) -> Tuple[List[Token], Optional[str]]:
    """执行词法分析
    
    Args:
        source_code: 源代码字符串
        
    Returns:
        (Token列表, 错误信息) 元组
    """
    try:
        lexer = Lexer(source_code)
        tokens = lexer.分析()
        return tokens, None
    except LexerError as e:
        return [], str(e)
    except Exception as e:
        return [], f"词法分析时发生未知错误: {str(e)}"


if __name__ == "__main__":
    # 测试代码
    test_code = '''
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
    
    tokens, error = 词法分析(test_code)
    if error:
        print(f"错误: {error}")
    else:
        for token in tokens:
            print(token)
