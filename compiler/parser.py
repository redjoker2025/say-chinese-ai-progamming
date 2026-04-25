# -*- coding: utf-8 -*-
"""
说人话AI编程 - 语法分析器
负责将Token序列转换为抽象语法树(AST)，支持所有中文语法结构
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any, Dict, Union
from enum import Enum
from .lexer import Token, TokenType, Lexer


class ASTNodeType(Enum):
    """AST节点类型"""
    
    # 程序
    程序 = "程序"
    
    # 变量定义
    变量定义 = "变量定义"
    整数定义 = "整数定义"
    小数定义 = "小数定义"
    文本定义 = "文本定义"
    布尔定义 = "布尔定义"
    列表定义 = "列表定义"
    字典定义 = "字典定义"
    集合定义 = "集合定义"
    元组定义 = "元组定义"
    空值定义 = "空值定义"
    
    # 类型转换
    类型转换为整数 = "类型转换为整数"
    类型转换为小数 = "类型转换为小数"
    类型转换为文本 = "类型转换为文本"
    类型转换为列表 = "类型转换为列表"
    获取变量类型 = "获取变量类型"
    
    # 输入输出
    打印 = "打印"
    打印换行 = "打印换行"
    打印不换行 = "打印不换行"
    输入 = "输入"
    输入整数 = "输入整数"
    输入小数 = "输入小数"
    格式化文本 = "格式化文本"
    打印到文件 = "打印到文件"
    从文件读取 = "从文件读取"
    清空控制台 = "清空控制台"
    
    # 条件判断
    如果语句 = "如果语句"
    否则如果语句 = "否则如果语句"
    否则语句 = "否则语句"
    三元表达式 = "三元表达式"
    判断是否为空 = "判断是否为空"
    判断是否为真 = "判断是否为真"
    判断是否在列表中 = "判断是否在列表中"
    判断是否大于 = "判断是否大于"
    判断是否等于 = "判断是否等于"
    判断是否包含 = "判断是否包含"
    
    # 循环
    循环N次 = "循环N次"
    当循环 = "当循环"
    遍历循环 = "遍历循环"
    数字遍历循环 = "数字遍历循环"
    跳过本次循环 = "跳过本次循环"
    跳出循环 = "跳出循环"
    无限循环 = "无限循环"
    循环直到 = "循环直到"
    枚举遍历 = "枚举遍历"
    
    # 函数
    函数定义 = "函数定义"
    无返回值函数定义 = "无返回值函数定义"
    函数调用 = "函数调用"
    调用函数 = "调用函数"
    匿名函数 = "匿名函数"
    返回语句 = "返回语句"
    导入模块 = "导入模块"
    从模块导入函数 = "从模块导入函数"
    递归调用函数 = "递归调用函数"
    
    # 类
    类定义 = "类定义"
    创建对象 = "创建对象"
    继承类 = "继承类"
    属性访问 = "属性访问"
    方法调用 = "方法调用"
    
    # 异常处理
    尝试执行 = "尝试执行"
    捕获错误 = "捕获错误"
    最终执行 = "最终执行"
    主动抛出错误 = "主动抛出错误"
    断言 = "断言"
    忽略错误执行 = "忽略错误执行"
    
    # 文件操作
    打开文件 = "打开文件"
    关闭文件 = "关闭文件"
    读取文件行 = "读取文件行"
    写入文件 = "写入文件"
    删除文件 = "删除文件"
    判断文件是否存在 = "判断文件是否存在"
    创建文件夹 = "创建文件夹"
    删除文件夹 = "删除文件夹"
    获取当前时间 = "获取当前时间"
    等待 = "等待"
    
    # 数学运算
    加法 = "加法"
    减法 = "减法"
    乘法 = "乘法"
    除法 = "除法"
    取余 = "取余"
    幂运算 = "幂运算"
    平方根 = "平方根"
    绝对值 = "绝对值"
    
    # 逻辑运算
    逻辑与 = "逻辑与"
    逻辑或 = "逻辑或"
    逻辑非 = "逻辑非"
    
    # 高级功能
    多线程执行 = "多线程执行"
    定时器 = "定时器"
    发送网络请求 = "发送网络请求"
    解析JSON文本 = "解析JSON文本"
    生成JSON文本 = "生成JSON文本"
    退出程序 = "退出程序"
    调试打印 = "调试打印"
    
    # 表达式
    二元运算 = "二元运算"
    一元运算 = "一元运算"
    字面量 = "字面量"
    标识符 = "标识符"
    列表字面量 = "列表字面量"
    字典字面量 = "字典字面量"
    集合字面量 = "集合字面量"
    元组字面量 = "元组字面量"
    索引访问 = "索引访问"
    切片访问 = "切片访问"
    赋值表达式 = "赋值表达式"
    复合赋值 = "复合赋值"
    
    # 代码块
    代码块 = "代码块"
    
    # 其他
    表达式语句 = "表达式语句"
    空语句 = "空语句"


@dataclass
class ASTNode:
    """AST节点"""
    类型: ASTNodeType
    值: Any = None
    子节点: List['ASTNode'] = field(default_factory=list)
    属性: Dict[str, Any] = field(default_factory=dict)
    行号: int = 0
    列号: int = 0
    
    def __repr__(self):
        return f"ASTNode({self.类型.value}, 值={self.值}, 子节点数={len(self.子节点)})"
    
    def 添加子节点(self, node: 'ASTNode') -> None:
        """添加子节点"""
        self.子节点.append(node)
    
    def 转字典(self) -> dict:
        """转换为字典格式"""
        return {
            "类型": self.类型.value,
            "值": self.值,
            "子节点": [child.转字典() for child in self.子节点],
            "属性": self.属性,
            "位置": f"第{self.行号}行第{self.列号}列"
        }


class ParserError(Exception):
    """语法分析错误"""
    def __init__(self, message: str, line: int, column: int, suggestion: str = ""):
        self.message = message
        self.line = line
        self.column = column
        self.suggestion = suggestion
        super().__init__(f"第{line}行第{column}列: {message}\n修复建议: {suggestion}" if suggestion else f"第{line}行第{column}列: {message}")


class Parser:
    """语法分析器"""
    
    def __init__(self, tokens: List[Token]):
        """初始化语法分析器
        
        Args:
            tokens: Token列表
        """
        self.tokens = tokens
        self.pos = 0
        self.current_token: Optional[Token] = None
        self.前进()
    
    def 当前token(self) -> Optional[Token]:
        """获取当前Token"""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None
    
    def 前进(self) -> None:
        """前进到下一个Token"""
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
            self.pos += 1
        else:
            self.current_token = None
    
    def 回退(self) -> None:
        """回退到上一个Token"""
        if self.pos > 0:
            self.pos -= 1
            self.current_token = self.tokens[self.pos]
    
    def 期望(self, token_type: TokenType, message: str = "") -> Token:
        """期望特定类型的Token
        
        Args:
            token_type: 期望的Token类型
            message: 错误信息
            
        Returns:
            匹配的Token
            
        Raises:
            ParserError: 如果当前Token类型不匹配
        """
        if self.current_token and self.current_token.类型 == token_type:
            token = self.current_token
            self.前进()
            return token
        
        expected = token_type.name
        actual = self.current_token.类型.name if self.current_token else "文件结束"
        line = self.current_token.行号 if self.current_token else 0
        column = self.current_token.列号 if self.current_token else 0
        
        raise ParserError(
            message or f"期望 {expected}，但找到了 {actual}",
            line, column,
            f"请检查语法是否正确，确保在正确位置使用了 {expected}"
        )
    
    def 匹配(self, *token_types: TokenType) -> bool:
        """检查当前Token是否匹配指定类型
        
        Args:
            token_types: Token类型列表
            
        Returns:
            是否匹配
        """
        return self.current_token and self.current_token.类型 in token_types
    
    def 解析(self) -> ASTNode:
        """解析Token序列，生成AST
        
        Returns:
            AST根节点
        """
        program = ASTNode(ASTNodeType.程序, 行号=1, 列号=1)
        
        while self.current_token and self.current_token.类型 != TokenType.文件结束:
            try:
                statement = self.解析语句()
                if statement:
                    program.添加子节点(statement)
            except ParserError as e:
                raise e
        
        return program
    
    def 解析语句(self) -> Optional[ASTNode]:
        """解析语句"""
        if not self.current_token:
            return None
        
        token = self.current_token
        
        # 跳过换行
        if token.类型 == TokenType.换行:
            self.前进()
            return None
        
        # 跳过缩进/取消缩进
        if token.类型 in (TokenType.缩进, TokenType.取消缩进):
            self.前进()
            return None
        
        # 变量定义语句
        if token.类型 == TokenType.定义:
            return self.解析变量定义()
        
        if token.类型 == TokenType.整数关键词:
            return self.解析整数定义()
        
        if token.类型 == TokenType.小数关键词:
            return self.解析小数定义()
        
        if token.类型 == TokenType.文本关键词:
            return self.解析文本定义()
        
        if token.类型 == TokenType.是关键词:
            return self.解析布尔定义()
        
        if token.类型 == TokenType.列表关键词:
            return self.解析列表定义()
        
        if token.类型 == TokenType.字典关键词:
            return self.解析字典定义()
        
        if token.类型 == TokenType.集合关键词:
            return self.解析集合定义()
        
        if token.类型 == TokenType.元组关键词:
            return self.解析元组定义()
        
        if token.类型 == TokenType.空值关键词:
            return self.解析空值定义()
        
        # 条件语句
        if token.类型 == TokenType.如果:
            return self.解析如果语句()
        
        # 循环语句
        if token.类型 == TokenType.循环:
            return self.解析循环N次()
        
        if token.类型 == TokenType.当:
            return self.解析当循环()
        
        if token.类型 == TokenType.遍历:
            return self.解析遍历循环()
        
        if token.类型 == TokenType.无限循环:
            return self.解析无限循环()
        
        if token.类型 == TokenType.循环直到:
            return self.解析循环直到()
        
        if token.类型 == TokenType.枚举遍历:
            return self.解析枚举遍历()
        
        if token.类型 == TokenType.跳过本次循环:
            return self.解析跳过本次循环()
        
        if token.类型 == TokenType.跳出循环:
            return self.解析跳出循环()
        
        # 函数定义
        if token.类型 == TokenType.函数:
            return self.解析函数定义()
        
        if token.类型 == TokenType.无返回值函数:
            return self.解析无返回值函数定义()
        
        # 返回语句
        if token.类型 == TokenType.返回:
            return self.解析返回语句()
        
        # 类定义
        if token.类型 == TokenType.类:
            return self.解析类定义()
        
        # 异常处理
        if token.类型 == TokenType.尝试执行:
            return self.解析尝试执行()
        
        if token.类型 == TokenType.主动抛出错误:
            return self.解析主动抛出错误()
        
        if token.类型 == TokenType.断言:
            return self.解析断言()
        
        if token.类型 == TokenType.忽略错误执行:
            return self.解析忽略错误执行()
        
        # 导入语句
        if token.类型 == TokenType.导入模块:
            return self.解析导入模块()
        
        if token.类型 == TokenType.从模块导入函数:
            return self.解析从模块导入函数()
        
        # 内置函数调用
        if token.类型 in (
            TokenType.打印, TokenType.打印换行, TokenType.打印不换行,
            TokenType.输入, TokenType.输入整数, TokenType.输入小数,
            TokenType.格式化文本, TokenType.打印到文件, TokenType.从文件读取,
            TokenType.清空控制台, TokenType.类型转换为整数, TokenType.类型转换为小数,
            TokenType.类型转换为文本, TokenType.类型转换为列表, TokenType.获取变量类型,
            TokenType.判断是否为空, TokenType.判断是否为真, TokenType.判断是否在列表中,
            TokenType.判断是否大于, TokenType.判断是否等于, TokenType.判断是否包含,
            TokenType.打开文件, TokenType.关闭文件, TokenType.读取文件行,
            TokenType.写入文件, TokenType.删除文件, TokenType.判断文件是否存在,
            TokenType.创建文件夹, TokenType.删除文件夹, TokenType.获取当前时间,
            TokenType.等待, TokenType.加法, TokenType.减法, TokenType.乘法,
            TokenType.除法, TokenType.取余, TokenType.幂运算, TokenType.平方根,
            TokenType.绝对值, TokenType.逻辑与, TokenType.逻辑或,
            TokenType.多线程执行, TokenType.定时器, TokenType.发送网络请求,
            TokenType.解析JSON文本, TokenType.生成JSON文本, TokenType.退出程序,
            TokenType.调试打印, TokenType.调用函数, TokenType.创建对象,
            TokenType.继承类, TokenType.递归调用函数
        ):
            return self.解析内置函数调用()
        
        # 标识符（可能是赋值、函数调用或表达式）
        if token.类型 == TokenType.标识符:
            return self.解析标识符语句()
        
        # 表达式语句
        return self.解析表达式语句()
    
    def 解析代码块(self) -> ASTNode:
        """解析代码块"""
        block = ASTNode(ASTNodeType.代码块, 行号=self.current_token.行号 if self.current_token else 0)
        
        # 期望冒号
        self.期望(TokenType.冒号, "代码块应以冒号(:)开始")
        
        # 期望换行
        if self.current_token and self.current_token.类型 == TokenType.换行:
            self.前进()
        
        # 期望缩进
        if not self.匹配(TokenType.缩进):
            raise ParserError(
                "代码块缺少缩进",
                self.current_token.行号 if self.current_token else 0,
                self.current_token.列号 if self.current_token else 0,
                "请使用4个空格缩进代码块内容"
            )
        
        self.前进()  # 跳过缩进
        
        # 解析代码块内容
        while self.current_token and not self.匹配(TokenType.取消缩进, TokenType.文件结束):
            statement = self.解析语句()
            if statement:
                block.添加子节点(statement)
        
        # 期望取消缩进
        if self.匹配(TokenType.取消缩进):
            self.前进()
        
        return block
    
    def 解析变量定义(self) -> ASTNode:
        """解析变量定义语句"""
        token = self.current_token
        self.前进()  # 跳过 '定义'
        
        # 获取变量名
        name_token = self.期望(TokenType.标识符, "变量定义需要变量名")
        
        # 期望赋值符号
        self.期望(TokenType.赋值, "变量定义需要等号(=)")
        
        # 解析表达式
        value = self.解析表达式()
        
        node = ASTNode(ASTNodeType.变量定义, 行号=token.行号, 列号=token.列号)
        node.属性["变量名"] = name_token.值
        node.添加子节点(value)
        
        return node
    
    def 解析整数定义(self) -> ASTNode:
        """解析整数定义语句"""
        token = self.current_token
        self.前进()  # 跳过 '整数'
        
        name_token = self.期望(TokenType.标识符, "整数定义需要变量名")
        self.期望(TokenType.赋值, "整数定义需要等号(=)")
        value = self.解析表达式()
        
        node = ASTNode(ASTNodeType.整数定义, 行号=token.行号, 列号=token.列号)
        node.属性["变量名"] = name_token.值
        node.添加子节点(value)
        
        return node
    
    def 解析小数定义(self) -> ASTNode:
        """解析小数定义语句"""
        token = self.current_token
        self.前进()
        
        name_token = self.期望(TokenType.标识符, "小数定义需要变量名")
        self.期望(TokenType.赋值, "小数定义需要等号(=)")
        value = self.解析表达式()
        
        node = ASTNode(ASTNodeType.小数定义, 行号=token.行号, 列号=token.列号)
        node.属性["变量名"] = name_token.值
        node.添加子节点(value)
        
        return node
    
    def 解析文本定义(self) -> ASTNode:
        """解析文本定义语句"""
        token = self.current_token
        self.前进()
        
        name_token = self.期望(TokenType.标识符, "文本定义需要变量名")
        self.期望(TokenType.赋值, "文本定义需要等号(=)")
        value = self.解析表达式()
        
        node = ASTNode(ASTNodeType.文本定义, 行号=token.行号, 列号=token.列号)
        node.属性["变量名"] = name_token.值
        node.添加子节点(value)
        
        return node
    
    def 解析布尔定义(self) -> ASTNode:
        """解析布尔定义语句"""
        token = self.current_token
        self.前进()
        
        name_token = self.期望(TokenType.标识符, "布尔定义需要变量名")
        self.期望(TokenType.赋值, "布尔定义需要等号(=)")
        value = self.解析表达式()
        
        node = ASTNode(ASTNodeType.布尔定义, 行号=token.行号, 列号=token.列号)
        node.属性["变量名"] = name_token.值
        node.添加子节点(value)
        
        return node
    
    def 解析列表定义(self) -> ASTNode:
        """解析列表定义语句"""
        token = self.current_token
        self.前进()
        
        name_token = self.期望(TokenType.标识符, "列表定义需要变量名")
        self.期望(TokenType.赋值, "列表定义需要等号(=)")
        value = self.解析表达式()
        
        node = ASTNode(ASTNodeType.列表定义, 行号=token.行号, 列号=token.列号)
        node.属性["变量名"] = name_token.值
        node.添加子节点(value)
        
        return node
    
    def 解析字典定义(self) -> ASTNode:
        """解析字典定义语句"""
        token = self.current_token
        self.前进()
        
        name_token = self.期望(TokenType.标识符, "字典定义需要变量名")
        self.期望(TokenType.赋值, "字典定义需要等号(=)")
        value = self.解析表达式()
        
        node = ASTNode(ASTNodeType.字典定义, 行号=token.行号, 列号=token.列号)
        node.属性["变量名"] = name_token.值
        node.添加子节点(value)
        
        return node
    
    def 解析集合定义(self) -> ASTNode:
        """解析集合定义语句"""
        token = self.current_token
        self.前进()
        
        name_token = self.期望(TokenType.标识符, "集合定义需要变量名")
        self.期望(TokenType.赋值, "集合定义需要等号(=)")
        value = self.解析表达式()
        
        node = ASTNode(ASTNodeType.集合定义, 行号=token.行号, 列号=token.列号)
        node.属性["变量名"] = name_token.值
        node.添加子节点(value)
        
        return node
    
    def 解析元组定义(self) -> ASTNode:
        """解析元组定义语句"""
        token = self.current_token
        self.前进()
        
        name_token = self.期望(TokenType.标识符, "元组定义需要变量名")
        self.期望(TokenType.赋值, "元组定义需要等号(=)")
        value = self.解析表达式()
        
        node = ASTNode(ASTNodeType.元组定义, 行号=token.行号, 列号=token.列号)
        node.属性["变量名"] = name_token.值
        node.添加子节点(value)
        
        return node
    
    def 解析空值定义(self) -> ASTNode:
        """解析空值定义语句"""
        token = self.current_token
        self.前进()
        
        name_token = self.期望(TokenType.标识符, "空值定义需要变量名")
        self.期望(TokenType.赋值, "空值定义需要等号(=)")
        
        # 期望 '空'
        if self.匹配(TokenType.空值):
            self.前进()
        
        node = ASTNode(ASTNodeType.空值定义, 行号=token.行号, 列号=token.列号)
        node.属性["变量名"] = name_token.值
        
        return node
    
    def 解析如果语句(self) -> ASTNode:
        """解析如果语句"""
        token = self.current_token
        self.前进()  # 跳过 '如果'
        
        # 解析条件
        condition = self.解析表达式()
        
        # 期望 '那么'（可选，保持向后兼容）
        if self.匹配(TokenType.那么):
            self.前进()
        
        # 解析代码块
        then_block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.如果语句, 行号=token.行号, 列号=token.列号)
        node.添加子节点(condition)
        node.添加子节点(then_block)
        
        # 检查是否有 '否则如果' 或 '否则'
        while self.匹配(TokenType.否则如果):
            else_if_node = self.解析否则如果语句()
            node.添加子节点(else_if_node)
        
        if self.匹配(TokenType.否则):
            else_node = self.解析否则语句()
            node.添加子节点(else_node)
        
        return node
    
    def 解析否则如果语句(self) -> ASTNode:
        """解析否则如果语句"""
        token = self.current_token
        self.前进()  # 跳过 '否则如果'
        
        condition = self.解析表达式()
        self.期望(TokenType.那么, "否则如果语句需要 '那么' 关键词")
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.否则如果语句, 行号=token.行号, 列号=token.列号)
        node.添加子节点(condition)
        node.添加子节点(block)
        
        return node
    
    def 解析否则语句(self) -> ASTNode:
        """解析否则语句"""
        token = self.current_token
        self.前进()  # 跳过 '否则'
        
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.否则语句, 行号=token.行号, 列号=token.列号)
        node.添加子节点(block)
        
        return node
    
    def 解析循环N次(self) -> ASTNode:
        """解析循环N次语句"""
        token = self.current_token
        self.前进()  # 跳过 '循环'
        
        # 解析次数
        count = self.解析表达式()
        
        # 期望 '次'（可选，保持向后兼容）
        if self.匹配(TokenType.次):
            self.前进()
        
        # 解析代码块
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.循环N次, 行号=token.行号, 列号=token.列号)
        node.添加子节点(count)
        node.添加子节点(block)
        
        return node
    
    def 解析当循环(self) -> ASTNode:
        """解析当循环语句"""
        token = self.current_token
        self.前进()  # 跳过 '当'
        
        # 解析条件
        condition = self.解析表达式()
        
        # 期望 '循环'（可选，保持向后兼容）
        if self.匹配(TokenType.循环):
            self.前进()
        
        # 解析代码块
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.当循环, 行号=token.行号, 列号=token.列号)
        node.添加子节点(condition)
        node.添加子节点(block)
        
        return node
    
    def 解析遍历循环(self) -> ASTNode:
        """解析遍历循环语句 - 支持 '对于 元素 在 列表中:' 或 '遍历 列表 中的 元素:'"""
        token = self.current_token
        self.前进()  # 跳过 '遍历' 或 '对于'
        
        # 先尝试新语法：对于 元素 在 列表中:
        element = None
        iterable = None
        
        # 检查下一个token是不是标识符（变量名）
        if self.匹配(TokenType.标识符):
            # 新语法：对于 元素 在 列表中:
            element = self.期望(TokenType.标识符)
            # 期望 '在' 或 '中的'
            if self.匹配(TokenType.中的, TokenType.中的):
                self.前进()
            # 解析可迭代对象
            iterable = self.解析表达式()
        else:
            # 旧语法：遍历 列表 中的 元素:
            iterable = self.解析表达式()
            # 期望 '中的' 或 '在'
            if self.匹配(TokenType.中的, TokenType.中的):
                self.前进()
            # 获取元素变量名
            element = self.期望(TokenType.标识符, "遍历语句需要元素变量名")
        
        # 解析代码块
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.遍历循环, 行号=token.行号, 列号=token.列号)
        node.属性["元素变量"] = element.值
        node.添加子节点(iterable)
        node.添加子节点(block)
        
        return node
    
    def 解析无限循环(self) -> ASTNode:
        """解析无限循环语句"""
        token = self.current_token
        self.前进()  # 跳过 '无限循环'
        
        # 期望冒号
        self.期望(TokenType.冒号, "无限循环语句需要冒号(:)")
        
        # 解析代码块
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.无限循环, 行号=token.行号, 列号=token.列号)
        node.添加子节点(block)
        
        return node
    
    def 解析循环直到(self) -> ASTNode:
        """解析循环直到语句"""
        token = self.current_token
        self.前进()  # 跳过 '循环直到'
        
        # 解析条件
        condition = self.解析表达式()
        
        # 期望 '成立'
        self.期望(TokenType.成立, "循环直到语句需要 '成立' 关键词")
        
        # 期望冒号
        self.期望(TokenType.冒号, "循环直到语句需要冒号(:)")
        
        # 解析代码块
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.循环直到, 行号=token.行号, 列号=token.列号)
        node.添加子节点(condition)
        node.添加子节点(block)
        
        return node
    
    def 解析枚举遍历(self) -> ASTNode:
        """解析枚举遍历语句"""
        token = self.current_token
        self.前进()  # 跳过 '枚举遍历'
        
        # 期望左括号
        self.期望(TokenType.左括号, "枚举遍历需要左括号(")
        
        # 获取列表名
        list_name = self.期望(TokenType.标识符, "枚举遍历需要列表名")
        
        # 期望右括号
        self.期望(TokenType.右括号, "枚举遍历需要右括号)")
        
        # 期望冒号
        self.期望(TokenType.冒号, "枚举遍历语句需要冒号(:)")
        
        # 解析代码块
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.枚举遍历, 行号=token.行号, 列号=token.列号)
        node.属性["列表名"] = list_name.值
        node.添加子节点(block)
        
        return node
    
    def 解析跳过本次循环(self) -> ASTNode:
        """解析跳过本次循环语句"""
        token = self.current_token
        self.前进()  # 跳过 '跳过本次循环'
        
        return ASTNode(ASTNodeType.跳过本次循环, 行号=token.行号, 列号=token.列号)
    
    def 解析跳出循环(self) -> ASTNode:
        """解析跳出循环语句"""
        token = self.current_token
        self.前进()  # 跳过 '跳出循环'
        
        return ASTNode(ASTNodeType.跳出循环, 行号=token.行号, 列号=token.列号)
    
    def 解析函数定义(self) -> ASTNode:
        """解析函数定义语句"""
        token = self.current_token
        self.前进()  # 跳过 '函数'
        
        # 获取函数名
        name_token = self.期望(TokenType.标识符, "函数定义需要函数名")
        
        # 期望左括号
        self.期望(TokenType.左括号, "函数定义需要左括号(")
        
        # 解析参数列表
        params = []
        default_values = {}
        
        while not self.匹配(TokenType.右括号):
            param = self.期望(TokenType.标识符, "函数参数需要参数名")
            params.append(param.值)
            
            # 检查是否有默认值
            if self.匹配(TokenType.赋值):
                self.前进()
                default_value = self.解析表达式()
                default_values[param.值] = default_value
            
            if not self.匹配(TokenType.右括号):
                self.期望(TokenType.逗号, "参数之间需要逗号分隔")
        
        # 期望右括号
        self.期望(TokenType.右括号, "函数定义需要右括号)")
        
        # 解析代码块
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.函数定义, 行号=token.行号, 列号=token.列号)
        node.属性["函数名"] = name_token.值
        node.属性["参数列表"] = params
        node.属性["默认值"] = default_values
        node.添加子节点(block)
        
        return node
    
    def 解析无返回值函数定义(self) -> ASTNode:
        """解析无返回值函数定义语句"""
        token = self.current_token
        self.前进()  # 跳过 '无返回值函数'
        
        name_token = self.期望(TokenType.标识符, "函数定义需要函数名")
        self.期望(TokenType.左括号, "函数定义需要左括号(")
        
        params = []
        while not self.匹配(TokenType.右括号):
            param = self.期望(TokenType.标识符, "函数参数需要参数名")
            params.append(param.值)
            if not self.匹配(TokenType.右括号):
                self.期望(TokenType.逗号, "参数之间需要逗号分隔")
        
        self.期望(TokenType.右括号, "函数定义需要右括号)")
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.无返回值函数定义, 行号=token.行号, 列号=token.列号)
        node.属性["函数名"] = name_token.值
        node.属性["参数列表"] = params
        node.添加子节点(block)
        
        return node
    
    def 解析返回语句(self) -> ASTNode:
        """解析返回语句"""
        token = self.current_token
        self.前进()  # 跳过 '返回'
        
        # 解析返回值（可选）
        value = None
        if not self.匹配(TokenType.换行, TokenType.文件结束):
            value = self.解析表达式()
        
        node = ASTNode(ASTNodeType.返回语句, 行号=token.行号, 列号=token.列号)
        if value:
            node.添加子节点(value)
        
        return node
    
    def 解析类定义(self) -> ASTNode:
        """解析类定义语句"""
        token = self.current_token
        self.前进()  # 跳过 '类'
        
        # 获取类名
        name_token = self.期望(TokenType.标识符, "类定义需要类名")
        
        # 检查是否有继承
        parent_class = None
        if self.匹配(TokenType.左括号):
            self.前进()
            parent = self.期望(TokenType.标识符, "继承需要父类名")
            parent_class = parent.值
            self.期望(TokenType.右括号, "继承需要右括号)")
        
        # 期望冒号
        self.期望(TokenType.冒号, "类定义需要冒号(:)")
        
        # 解析类体
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.类定义, 行号=token.行号, 列号=token.列号)
        node.属性["类名"] = name_token.值
        node.属性["父类"] = parent_class
        node.添加子节点(block)
        
        return node
    
    def 解析尝试执行(self) -> ASTNode:
        """解析尝试执行语句"""
        token = self.current_token
        self.前进()  # 跳过 '尝试执行'
        
        # 解析try块
        try_block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.尝试执行, 行号=token.行号, 列号=token.列号)
        node.添加子节点(try_block)
        
        # 检查是否有捕获错误
        if self.匹配(TokenType.捕获错误):
            catch_node = self.解析捕获错误()
            node.添加子节点(catch_node)
        
        # 检查是否有最终执行
        if self.匹配(TokenType.最终执行):
            finally_node = self.解析最终执行()
            node.添加子节点(finally_node)
        
        return node
    
    def 解析捕获错误(self) -> ASTNode:
        """解析捕获错误语句"""
        token = self.current_token
        self.前进()  # 跳过 '捕获错误'
        
        # 获取错误类型（可选）
        error_type = None
        if self.匹配(TokenType.标识符):
            error_type = self.current_token.值
            self.前进()
        
        # 解析处理代码块
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.捕获错误, 行号=token.行号, 列号=token.列号)
        node.属性["错误类型"] = error_type
        node.添加子节点(block)
        
        return node
    
    def 解析最终执行(self) -> ASTNode:
        """解析最终执行语句"""
        token = self.current_token
        self.前进()  # 跳过 '最终执行'
        
        block = self.解析代码块()
        
        node = ASTNode(ASTNodeType.最终执行, 行号=token.行号, 列号=token.列号)
        node.添加子节点(block)
        
        return node
    
    def 解析主动抛出错误(self) -> ASTNode:
        """解析主动抛出错误语句"""
        token = self.current_token
        self.前进()  # 跳过 '主动抛出错误'
        
        # 期望左括号
        self.期望(TokenType.左括号, "主动抛出错误需要左括号(")
        
        # 获取错误信息
        message = self.解析表达式()
        
        # 期望右括号
        self.期望(TokenType.右括号, "主动抛出错误需要右括号)")
        
        node = ASTNode(ASTNodeType.主动抛出错误, 行号=token.行号, 列号=token.列号)
        node.添加子节点(message)
        
        return node
    
    def 解析断言(self) -> ASTNode:
        """解析断言语句"""
        token = self.current_token
        self.前进()  # 跳过 '断言'
        
        # 期望左括号
        self.期望(TokenType.左括号, "断言需要左括号(")
        
        # 获取条件
        condition = self.解析表达式()
        
        # 检查是否有错误信息
        message = None
        if self.匹配(TokenType.逗号):
            self.前进()
            message = self.解析表达式()
        
        # 期望右括号
        self.期望(TokenType.右括号, "断言需要右括号)")
        
        node = ASTNode(ASTNodeType.断言, 行号=token.行号, 列号=token.列号)
        node.添加子节点(condition)
        if message:
            node.添加子节点(message)
        
        return node
    
    def 解析忽略错误执行(self) -> ASTNode:
        """解析忽略错误执行语句"""
        token = self.current_token
        self.前进()  # 跳过 '忽略错误执行'
        
        # 期望左括号
        self.期望(TokenType.左括号, "忽略错误执行需要左括号(")
        
        # 解析代码块（作为表达式）
        code = self.解析表达式()
        
        # 期望右括号
        self.期望(TokenType.右括号, "忽略错误执行需要右括号)")
        
        node = ASTNode(ASTNodeType.忽略错误执行, 行号=token.行号, 列号=token.列号)
        node.添加子节点(code)
        
        return node
    
    def 解析导入模块(self) -> ASTNode:
        """解析导入模块语句"""
        token = self.current_token
        self.前进()  # 跳过 '导入模块'
        
        # 期望左括号
        self.期望(TokenType.左括号, "导入模块需要左括号(")
        
        # 获取模块名
        module_name = self.期望(TokenType.字符串字面量, "导入模块需要模块名（字符串）")
        
        # 期望右括号
        self.期望(TokenType.右括号, "导入模块需要右括号)")
        
        node = ASTNode(ASTNodeType.导入模块, 行号=token.行号, 列号=token.列号)
        node.属性["模块名"] = module_name.值
        
        return node
    
    def 解析从模块导入函数(self) -> ASTNode:
        """解析从模块导入函数语句"""
        token = self.current_token
        self.前进()  # 跳过 '从模块导入函数'
        
        # 期望左括号
        self.期望(TokenType.左括号, "从模块导入函数需要左括号(")
        
        # 获取模块名
        module_name = self.期望(TokenType.字符串字面量, "需要模块名（字符串）")
        
        # 期望逗号
        self.期望(TokenType.逗号, "模块名和函数名之间需要逗号分隔")
        
        # 获取函数名
        func_name = self.期望(TokenType.字符串字面量, "需要函数名（字符串）")
        
        # 期望右括号
        self.期望(TokenType.右括号, "从模块导入函数需要右括号)")
        
        node = ASTNode(ASTNodeType.从模块导入函数, 行号=token.行号, 列号=token.列号)
        node.属性["模块名"] = module_name.值
        node.属性["函数名"] = func_name.值
        
        return node
    
    def 解析内置函数调用(self) -> ASTNode:
        """解析内置函数调用"""
        token = self.current_token
        func_type = token.类型
        self.前进()  # 跳过函数名
        
        # 映射Token类型到AST节点类型
        type_mapping = {
            TokenType.打印: ASTNodeType.打印,
            TokenType.打印换行: ASTNodeType.打印换行,
            TokenType.打印不换行: ASTNodeType.打印不换行,
            TokenType.输入: ASTNodeType.输入,
            TokenType.输入整数: ASTNodeType.输入整数,
            TokenType.输入小数: ASTNodeType.输入小数,
            TokenType.格式化文本: ASTNodeType.格式化文本,
            TokenType.打印到文件: ASTNodeType.打印到文件,
            TokenType.从文件读取: ASTNodeType.从文件读取,
            TokenType.清空控制台: ASTNodeType.清空控制台,
            TokenType.类型转换为整数: ASTNodeType.类型转换为整数,
            TokenType.类型转换为小数: ASTNodeType.类型转换为小数,
            TokenType.类型转换为文本: ASTNodeType.类型转换为文本,
            TokenType.类型转换为列表: ASTNodeType.类型转换为列表,
            TokenType.获取变量类型: ASTNodeType.获取变量类型,
            TokenType.判断是否为空: ASTNodeType.判断是否为空,
            TokenType.判断是否为真: ASTNodeType.判断是否为真,
            TokenType.判断是否在列表中: ASTNodeType.判断是否在列表中,
            TokenType.判断是否大于: ASTNodeType.判断是否大于,
            TokenType.判断是否等于: ASTNodeType.判断是否等于,
            TokenType.判断是否包含: ASTNodeType.判断是否包含,
            TokenType.打开文件: ASTNodeType.打开文件,
            TokenType.关闭文件: ASTNodeType.关闭文件,
            TokenType.读取文件行: ASTNodeType.读取文件行,
            TokenType.写入文件: ASTNodeType.写入文件,
            TokenType.删除文件: ASTNodeType.删除文件,
            TokenType.判断文件是否存在: ASTNodeType.判断文件是否存在,
            TokenType.创建文件夹: ASTNodeType.创建文件夹,
            TokenType.删除文件夹: ASTNodeType.删除文件夹,
            TokenType.获取当前时间: ASTNodeType.获取当前时间,
            TokenType.等待: ASTNodeType.等待,
            TokenType.加法: ASTNodeType.加法,
            TokenType.减法: ASTNodeType.减法,
            TokenType.乘法: ASTNodeType.乘法,
            TokenType.除法: ASTNodeType.除法,
            TokenType.取余: ASTNodeType.取余,
            TokenType.幂运算: ASTNodeType.幂运算,
            TokenType.平方根: ASTNodeType.平方根,
            TokenType.绝对值: ASTNodeType.绝对值,
            TokenType.逻辑与: ASTNodeType.逻辑与,
            TokenType.逻辑或: ASTNodeType.逻辑或,
            TokenType.多线程执行: ASTNodeType.多线程执行,
            TokenType.定时器: ASTNodeType.定时器,
            TokenType.发送网络请求: ASTNodeType.发送网络请求,
            TokenType.解析JSON文本: ASTNodeType.解析JSON文本,
            TokenType.生成JSON文本: ASTNodeType.生成JSON文本,
            TokenType.退出程序: ASTNodeType.退出程序,
            TokenType.调试打印: ASTNodeType.调试打印,
            TokenType.调用函数: ASTNodeType.调用函数,
            TokenType.创建对象: ASTNodeType.创建对象,
            TokenType.继承类: ASTNodeType.继承类,
            TokenType.递归调用函数: ASTNodeType.递归调用函数,
        }
        
        node_type = type_mapping.get(func_type, ASTNodeType.函数调用)
        node = ASTNode(node_type, 行号=token.行号, 列号=token.列号)
        node.属性["函数名"] = token.值
        
        # 解析参数
        if self.匹配(TokenType.左括号):
            self.前进()  # 跳过左括号
            
            while not self.匹配(TokenType.右括号):
                arg = self.解析表达式()
                node.添加子节点(arg)
                
                if not self.匹配(TokenType.右括号):
                    self.期望(TokenType.逗号, "参数之间需要逗号分隔")
            
            self.期望(TokenType.右括号, "函数调用需要右括号)")
        
        return node
    
    def 解析标识符语句(self) -> ASTNode:
        """解析标识符语句（赋值或函数调用）"""
        name_token = self.current_token
        self.前进()  # 跳过标识符
        
        # 检查是否是赋值
        if self.匹配(TokenType.赋值):
            self.前进()  # 跳过等号
            value = self.解析表达式()
            
            node = ASTNode(ASTNodeType.赋值表达式, 行号=name_token.行号, 列号=name_token.列号)
            node.属性["变量名"] = name_token.值
            node.添加子节点(value)
            
            return node
        
        # 检查是否是复合赋值
        if self.匹配(TokenType.加等于, TokenType.减等于, TokenType.乘等于, TokenType.除等于):
            op = self.current_token
            self.前进()
            value = self.解析表达式()
            
            node = ASTNode(ASTNodeType.复合赋值, 行号=name_token.行号, 列号=name_token.列号)
            node.属性["变量名"] = name_token.值
            node.属性["运算符"] = op.值
            node.添加子节点(value)
            
            return node
        
        # 检查是否是函数调用
        if self.匹配(TokenType.左括号):
            self.前进()  # 跳过左括号
            
            node = ASTNode(ASTNodeType.函数调用, 行号=name_token.行号, 列号=name_token.列号)
            node.属性["函数名"] = name_token.值
            
            while not self.匹配(TokenType.右括号):
                arg = self.解析表达式()
                node.添加子节点(arg)
                
                if not self.匹配(TokenType.右括号):
                    self.期望(TokenType.逗号, "参数之间需要逗号分隔")
            
            self.期望(TokenType.右括号, "函数调用需要右括号)")
            
            return node
        
        # 检查是否是属性访问或方法调用
        if self.匹配(TokenType.点号):
            return self.解析属性访问或方法调用(name_token)
        
        # 否则返回标识符节点
        return ASTNode(ASTNodeType.标识符, 值=name_token.值, 行号=name_token.行号, 列号=name_token.列号)
    
    def 解析属性访问或方法调用(self, obj_token: Token) -> ASTNode:
        """解析属性访问或方法调用"""
        self.前进()  # 跳过点号
        
        # 获取属性名或方法名
        attr_token = self.期望(TokenType.标识符, "属性访问需要属性名")
        
        # 检查是否是方法调用
        if self.匹配(TokenType.左括号):
            self.前进()  # 跳过左括号
            
            node = ASTNode(ASTNodeType.方法调用, 行号=obj_token.行号, 列号=obj_token.列号)
            node.属性["对象名"] = obj_token.值
            node.属性["方法名"] = attr_token.值
            
            while not self.匹配(TokenType.右括号):
                arg = self.解析表达式()
                node.添加子节点(arg)
                
                if not self.匹配(TokenType.右括号):
                    self.期望(TokenType.逗号, "参数之间需要逗号分隔")
            
            self.期望(TokenType.右括号, "方法调用需要右括号)")
            
            return node
        
        # 属性访问
        node = ASTNode(ASTNodeType.属性访问, 行号=obj_token.行号, 列号=obj_token.列号)
        node.属性["对象名"] = obj_token.值
        node.属性["属性名"] = attr_token.值
        
        return node
    
    def 解析表达式语句(self) -> ASTNode:
        """解析表达式语句"""
        expr = self.解析表达式()
        
        node = ASTNode(ASTNodeType.表达式语句, 行号=expr.行号, 列号=expr.列号)
        node.添加子节点(expr)
        
        return node
    
    def 解析表达式(self) -> ASTNode:
        """解析表达式"""
        return self.解析或表达式()
    
    def 解析或表达式(self) -> ASTNode:
        """解析或表达式"""
        left = self.解析与表达式()
        
        while self.匹配(TokenType.或, TokenType.逻辑或):
            op = self.current_token
            self.前进()
            right = self.解析与表达式()
            
            node = ASTNode(ASTNodeType.二元运算, 行号=op.行号, 列号=op.列号)
            node.属性["运算符"] = "或"
            node.添加子节点(left)
            node.添加子节点(right)
            left = node
        
        return left
    
    def 解析与表达式(self) -> ASTNode:
        """解析与表达式"""
        left = self.解析非表达式()
        
        while self.匹配(TokenType.与, TokenType.逻辑与):
            op = self.current_token
            self.前进()
            right = self.解析非表达式()
            
            node = ASTNode(ASTNodeType.二元运算, 行号=op.行号, 列号=op.列号)
            node.属性["运算符"] = "与"
            node.添加子节点(left)
            node.添加子节点(right)
            left = node
        
        return left
    
    def 解析非表达式(self) -> ASTNode:
        """解析非表达式"""
        if self.匹配(TokenType.非):
            op = self.current_token
            self.前进()
            operand = self.解析非表达式()
            
            node = ASTNode(ASTNodeType.一元运算, 行号=op.行号, 列号=op.列号)
            node.属性["运算符"] = "非"
            node.添加子节点(operand)
            
            return node
        
        return self.解析比较表达式()
    
    def 解析比较表达式(self) -> ASTNode:
        """解析比较表达式"""
        left = self.解析加减表达式()
        
        while self.匹配(TokenType.等于, TokenType.不等于, TokenType.大于, 
                       TokenType.小于, TokenType.大于等于, TokenType.小于等于):
            op = self.current_token
            self.前进()
            right = self.解析加减表达式()
            
            node = ASTNode(ASTNodeType.二元运算, 行号=op.行号, 列号=op.列号)
            node.属性["运算符"] = op.值
            node.添加子节点(left)
            node.添加子节点(right)
            left = node
        
        return left
    
    def 解析加减表达式(self) -> ASTNode:
        """解析加减表达式"""
        left = self.解析乘除表达式()
        
        while self.匹配(TokenType.加号, TokenType.减号):
            op = self.current_token
            self.前进()
            right = self.解析乘除表达式()
            
            node = ASTNode(ASTNodeType.二元运算, 行号=op.行号, 列号=op.列号)
            node.属性["运算符"] = op.值
            node.添加子节点(left)
            node.添加子节点(right)
            left = node
        
        return left
    
    def 解析乘除表达式(self) -> ASTNode:
        """解析乘除表达式"""
        left = self.解析幂表达式()
        
        while self.匹配(TokenType.乘号, TokenType.除号, TokenType.取余号):
            op = self.current_token
            self.前进()
            right = self.解析幂表达式()
            
            node = ASTNode(ASTNodeType.二元运算, 行号=op.行号, 列号=op.列号)
            node.属性["运算符"] = op.值
            node.添加子节点(left)
            node.添加子节点(right)
            left = node
        
        return left
    
    def 解析幂表达式(self) -> ASTNode:
        """解析幂表达式"""
        left = self.解析一元表达式()
        
        if self.匹配(TokenType.幂号):
            op = self.current_token
            self.前进()
            right = self.解析幂表达式()  # 右结合
            
            node = ASTNode(ASTNodeType.二元运算, 行号=op.行号, 列号=op.列号)
            node.属性["运算符"] = "**"
            node.添加子节点(left)
            node.添加子节点(right)
            return node
        
        return left
    
    def 解析一元表达式(self) -> ASTNode:
        """解析一元表达式"""
        if self.匹配(TokenType.减号):
            op = self.current_token
            self.前进()
            operand = self.解析一元表达式()
            
            node = ASTNode(ASTNodeType.一元运算, 行号=op.行号, 列号=op.列号)
            node.属性["运算符"] = "-"
            node.添加子节点(operand)
            
            return node
        
        return self.解析后缀表达式()
    
    def 解析后缀表达式(self) -> ASTNode:
        """解析后缀表达式"""
        left = self.解析基本表达式()
        
        while True:
            # 索引访问
            if self.匹配(TokenType.左方括号):
                self.前进()
                index = self.解析表达式()
                self.期望(TokenType.右方括号, "索引访问需要右方括号]")
                
                node = ASTNode(ASTNodeType.索引访问, 行号=left.行号, 列号=left.列号)
                node.添加子节点(left)
                node.添加子节点(index)
                left = node
            # 属性访问
            elif self.匹配(TokenType.点号):
                self.前进()
                attr = self.期望(TokenType.标识符, "属性访问需要属性名")
                
                # 检查是否是方法调用
                if self.匹配(TokenType.左括号):
                    self.前进()
                    
                    node = ASTNode(ASTNodeType.方法调用, 行号=left.行号, 列号=left.列号)
                    node.属性["方法名"] = attr.值
                    node.添加子节点(left)
                    
                    while not self.匹配(TokenType.右括号):
                        arg = self.解析表达式()
                        node.添加子节点(arg)
                        
                        if not self.匹配(TokenType.右括号):
                            self.期望(TokenType.逗号, "参数之间需要逗号分隔")
                    
                    self.期望(TokenType.右括号, "方法调用需要右括号)")
                    left = node
                else:
                    node = ASTNode(ASTNodeType.属性访问, 行号=left.行号, 列号=left.列号)
                    node.属性["属性名"] = attr.值
                    node.添加子节点(left)
                    left = node
            else:
                break
        
        return left
    
    def 解析基本表达式(self) -> ASTNode:
        """解析基本表达式"""
        token = self.current_token
        
        if not token:
            raise ParserError("意外的文件结束", 0, 0, "请检查代码是否完整")
        
        # 整数字面量
        if token.类型 == TokenType.整数字面量:
            self.前进()
            return ASTNode(ASTNodeType.字面量, 值=int(token.值), 行号=token.行号, 列号=token.列号)
        
        # 小数字面量
        if token.类型 == TokenType.小数字面量:
            self.前进()
            return ASTNode(ASTNodeType.字面量, 值=float(token.值), 行号=token.行号, 列号=token.列号)
        
        # 字符串字面量
        if token.类型 == TokenType.字符串字面量:
            self.前进()
            return ASTNode(ASTNodeType.字面量, 值=token.值, 行号=token.行号, 列号=token.列号)
        
        # 布尔字面量
        if token.类型 == TokenType.真:
            self.前进()
            return ASTNode(ASTNodeType.字面量, 值=True, 行号=token.行号, 列号=token.列号)
        
        if token.类型 == TokenType.假:
            self.前进()
            return ASTNode(ASTNodeType.字面量, 值=False, 行号=token.行号, 列号=token.列号)
        
        # 空值
        if token.类型 == TokenType.空值:
            self.前进()
            return ASTNode(ASTNodeType.字面量, 值=None, 行号=token.行号, 列号=token.列号)
        
        # 标识符
        if token.类型 == TokenType.标识符:
            self.前进()
            
            # 检查是否是函数调用
            if self.匹配(TokenType.左括号):
                self.前进()
                
                node = ASTNode(ASTNodeType.函数调用, 行号=token.行号, 列号=token.列号)
                node.属性["函数名"] = token.值
                
                while not self.匹配(TokenType.右括号):
                    arg = self.解析表达式()
                    node.添加子节点(arg)
                    
                    if not self.匹配(TokenType.右括号):
                        self.期望(TokenType.逗号, "参数之间需要逗号分隔")
                
                self.期望(TokenType.右括号, "函数调用需要右括号)")
                
                return node
            
            return ASTNode(ASTNodeType.标识符, 值=token.值, 行号=token.行号, 列号=token.列号)
        
        # 括号表达式
        if token.类型 == TokenType.左括号:
            self.前进()
            expr = self.解析表达式()
            self.期望(TokenType.右括号, "括号表达式需要右括号)")
            return expr
        
        # 列表字面量
        if token.类型 == TokenType.左方括号:
            return self.解析列表字面量()
        
        # 字典字面量
        if token.类型 == TokenType.左花括号:
            return self.解析字典或集合字面量()
        
        # 元组字面量
        if token.类型 == TokenType.左括号:
            return self.解析元组字面量()
        
        raise ParserError(
            f"无法解析的表达式: {token.值}",
            token.行号, token.列号,
            "请检查语法是否正确"
        )
    
    def 解析列表字面量(self) -> ASTNode:
        """解析列表字面量"""
        token = self.current_token
        self.前进()  # 跳过 '['
        
        node = ASTNode(ASTNodeType.列表字面量, 行号=token.行号, 列号=token.列号)
        
        while not self.匹配(TokenType.右方括号):
            element = self.解析表达式()
            node.添加子节点(element)
            
            if not self.匹配(TokenType.右方括号):
                self.期望(TokenType.逗号, "列表元素之间需要逗号分隔")
        
        self.期望(TokenType.右方括号, "列表需要右方括号]")
        
        return node
    
    def 解析字典或集合字面量(self) -> ASTNode:
        """解析字典或集合字面量"""
        token = self.current_token
        self.前进()  # 跳过 '{'
        
        # 空字典
        if self.匹配(TokenType.右花括号):
            self.前进()
            return ASTNode(ASTNodeType.字典字面量, 行号=token.行号, 列号=token.列号)
        
        # 解析第一个元素
        first = self.解析表达式()
        
        # 检查是字典还是集合
        if self.匹配(TokenType.冒号):
            # 字典
            self.前进()
            value = self.解析表达式()
            
            node = ASTNode(ASTNodeType.字典字面量, 行号=token.行号, 列号=token.列号)
            
            # 添加第一个键值对
            pair = ASTNode(ASTNodeType.字面量, 行号=first.行号, 列号=first.列号)
            pair.添加子节点(first)
            pair.添加子节点(value)
            node.添加子节点(pair)
            
            while not self.匹配(TokenType.右花括号):
                self.期望(TokenType.逗号, "字典元素之间需要逗号分隔")
                
                key = self.解析表达式()
                self.期望(TokenType.冒号, "字典键值对需要冒号分隔")
                value = self.解析表达式()
                
                pair = ASTNode(ASTNodeType.字面量, 行号=key.行号, 列号=key.列号)
                pair.添加子节点(key)
                pair.添加子节点(value)
                node.添加子节点(pair)
            
            self.期望(TokenType.右花括号, "字典需要右花括号}")
            
            return node
        else:
            # 集合
            node = ASTNode(ASTNodeType.集合字面量, 行号=token.行号, 列号=token.列号)
            node.添加子节点(first)
            
            while not self.匹配(TokenType.右花括号):
                self.期望(TokenType.逗号, "集合元素之间需要逗号分隔")
                element = self.解析表达式()
                node.添加子节点(element)
            
            self.期望(TokenType.右花括号, "集合需要右花括号}")
            
            return node
    
    def 解析元组字面量(self) -> ASTNode:
        """解析元组字面量"""
        token = self.current_token
        self.前进()  # 跳过 '('
        
        node = ASTNode(ASTNodeType.元组字面量, 行号=token.行号, 列号=token.列号)
        
        while not self.匹配(TokenType.右括号):
            element = self.解析表达式()
            node.添加子节点(element)
            
            if not self.匹配(TokenType.右括号):
                self.期望(TokenType.逗号, "元组元素之间需要逗号分隔")
        
        self.期望(TokenType.右括号, "元组需要右括号)")
        
        return node


def 语法分析(tokens: List[Token]) -> tuple:
    """执行语法分析
    
    Args:
        tokens: Token列表
        
    Returns:
        (AST根节点, 错误信息) 元组
    """
    try:
        parser = Parser(tokens)
        ast = parser.解析()
        return ast, None
    except ParserError as e:
        return None, str(e)
    except Exception as e:
        return None, f"语法分析时发生未知错误: {str(e)}"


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
    
    from lexer import 词法分析
    tokens, error = 词法分析(test_code)
    if error:
        print(f"词法错误: {error}")
    else:
        ast, error = 语法分析
        if error:
            print(f"语法错误: {error}")
        else:
            print("AST解析成功!")
            print(ast.转字典())
