# -*- coding: utf-8 -*-
"""
说人话AI编程 - 执行引擎
负责执行AST，支持解释模式和编译模式，实现所有100个内置函数
"""

import sys
import os
import json
import time
import math
import threading
import traceback
from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from io import StringIO
from .parser import ASTNode, ASTNodeType


class ReturnValue(Exception):
    """返回值异常，用于函数返回"""
    def __init__(self, value: Any):
        self.value = value


class BreakException(Exception):
    """跳出循环异常"""
    pass


class ContinueException(Exception):
    """跳过本次循环异常"""
    pass


class RuntimeError(Exception):
    """运行时错误"""
    def __init__(self, message: str, line: int = 0, column: int = 0, suggestion: str = ""):
        self.message = message
        self.line = line
        self.column = column
        self.suggestion = suggestion
        super().__init__(f"第{line}行: {message}\n修复建议: {suggestion}" if suggestion else f"第{line}行: {message}")


@dataclass
class Variable:
    """变量"""
    名称: str
    值: Any
    类型: str = "未知"


@dataclass
class Function:
    """函数"""
    名称: str
    参数列表: List[str]
    代码块: ASTNode
    默认值: Dict[str, Any] = field(default_factory=dict)
    闭包环境: Dict[str, Variable] = field(default_factory=dict)


@dataclass
class Class:
    """类"""
    名称: str
    属性: Dict[str, Any]
    方法: Dict[str, Function]
    父类: Optional[str] = None


@dataclass
class Object:
    """对象"""
    类名: str
    属性: Dict[str, Any]


class Executor:
    """执行引擎"""
    
    def __init__(self, output_callback: Optional[Callable[[str], None]] = None,
                 input_callback: Optional[Callable[[str], str]] = None):
        """初始化执行引擎
        
        Args:
            output_callback: 输出回调函数
            input_callback: 输入回调函数
        """
        self.output_callback = output_callback or print
        self.input_callback = input_callback or input
        
        # 全局变量表
        self.global_vars: Dict[str, Variable] = {}
        
        # 局部变量栈
        self.local_var_stack: List[Dict[str, Variable]] = [{}]
        
        # 函数表
        self.functions: Dict[str, Function] = {}
        
        # 类表
        self.classes: Dict[str, Class] = {}
        
        # 导入的模块
        self.imported_modules: Dict[str, Any] = {}
        
        # 执行模式: "解释" 或 "编译"
        self.mode = "解释"
        
        # 是否正在运行
        self.running = False
        
        # 输出缓冲
        self.output_buffer = StringIO()
        
        # 初始化内置函数
        self.初始化内置函数()
    
    def 初始化内置函数(self):
        """初始化内置函数"""
        # 内置函数将在执行时直接调用Python对应函数
        pass
    
    @property
    def 当前作用域(self) -> Dict[str, Variable]:
        """获取当前作用域的变量表"""
        return self.local_var_stack[-1]
    
    def 获取变量(self, 名称: str) -> Any:
        """获取变量值
        
        Args:
            名称: 变量名
            
        Returns:
            变量值
            
        Raises:
            RuntimeError: 变量未定义
        """
        # 先在当前作用域查找
        if 名称 in self.当前作用域:
            return self.当前作用域[名称].值
        
        # 在全局作用域查找
        if 名称 in self.global_vars:
            return self.global_vars[名称].值
        
        raise RuntimeError(
            f"变量 '{名称}' 未定义",
            suggestion=f"请先定义变量 '{名称}'，例如: 定义 {名称} = 值"
        )
    
    def 设置变量(self, 名称: str, 值: Any, 类型: str = "未知") -> None:
        """设置变量值
        
        Args:
            名称: 变量名
            值: 变量值
            类型: 变量类型
        """
        # 如果变量在当前作用域已存在，更新它
        if 名称 in self.当前作用域:
            self.当前作用域[名称] = Variable(名称, 值, 类型)
            return
        
        # 如果变量在全局作用域已存在，更新它
        if 名称 in self.global_vars:
            self.global_vars[名称] = Variable(名称, 值, 类型)
            return
        
        # 否则在当前作用域创建新变量
        self.当前作用域[名称] = Variable(名称, 值, 类型)
    
    def 执行(self, ast: ASTNode) -> Any:
        """执行AST
        
        Args:
            ast: AST根节点
            
        Returns:
            执行结果
        """
        self.running = True
        self.global_vars.clear()
        self.local_var_stack = [{}]
        self.functions.clear()
        self.classes.clear()
        
        try:
            result = self.执行节点(ast)
            return result
        except RuntimeError:
            raise
        except Exception as e:
            raise RuntimeError(f"执行错误: {str(e)}", suggestion="请检查代码逻辑是否正确")
        finally:
            self.running = False
    
    def 执行节点(self, node: ASTNode) -> Any:
        """执行AST节点
        
        Args:
            node: AST节点
            
        Returns:
            执行结果
        """
        if node is None:
            return None
        
        node_type = node.类型
        
        # 程序
        if node_type == ASTNodeType.程序:
            return self.执行程序(node)
        
        # 变量定义
        if node_type == ASTNodeType.变量定义:
            return self.执行变量定义(node)
        
        if node_type == ASTNodeType.整数定义:
            return self.执行整数定义(node)
        
        if node_type == ASTNodeType.小数定义:
            return self.执行小数定义(node)
        
        if node_type == ASTNodeType.文本定义:
            return self.执行文本定义(node)
        
        if node_type == ASTNodeType.布尔定义:
            return self.执行布尔定义(node)
        
        if node_type == ASTNodeType.列表定义:
            return self.执行列表定义(node)
        
        if node_type == ASTNodeType.字典定义:
            return self.执行字典定义(node)
        
        if node_type == ASTNodeType.集合定义:
            return self.执行集合定义(node)
        
        if node_type == ASTNodeType.元组定义:
            return self.执行元组定义(node)
        
        if node_type == ASTNodeType.空值定义:
            return self.执行空值定义(node)
        
        # 条件语句
        if node_type == ASTNodeType.如果语句:
            return self.执行如果语句(node)
        
        # 循环语句
        if node_type == ASTNodeType.循环N次:
            return self.执行循环N次(node)
        
        if node_type == ASTNodeType.当循环:
            return self.执行当循环(node)
        
        if node_type == ASTNodeType.遍历循环:
            return self.执行遍历循环(node)
        
        if node_type == ASTNodeType.无限循环:
            return self.执行无限循环(node)
        
        if node_type == ASTNodeType.循环直到:
            return self.执行循环直到(node)
        
        if node_type == ASTNodeType.枚举遍历:
            return self.执行枚举遍历(node)
        
        if node_type == ASTNodeType.跳过本次循环:
            raise ContinueException()
        
        if node_type == ASTNodeType.跳出循环:
            raise BreakException()
        
        # 函数
        if node_type == ASTNodeType.函数定义:
            return self.执行函数定义(node)
        
        if node_type == ASTNodeType.无返回值函数定义:
            return self.执行无返回值函数定义(node)
        
        if node_type == ASTNodeType.返回语句:
            return self.执行返回语句(node)
        
        if node_type == ASTNodeType.函数调用:
            return self.执行函数调用(node)
        
        if node_type == ASTNodeType.调用函数:
            return self.执行调用函数(node)
        
        # 类
        if node_type == ASTNodeType.类定义:
            return self.执行类定义(node)
        
        if node_type == ASTNodeType.创建对象:
            return self.执行创建对象(node)
        
        if node_type == ASTNodeType.继承类:
            return self.执行继承类(node)
        
        if node_type == ASTNodeType.属性访问:
            return self.执行属性访问(node)
        
        if node_type == ASTNodeType.方法调用:
            return self.执行方法调用(node)
        
        # 异常处理
        if node_type == ASTNodeType.尝试执行:
            return self.执行尝试执行(node)
        
        if node_type == ASTNodeType.主动抛出错误:
            return self.执行主动抛出错误(node)
        
        if node_type == ASTNodeType.断言:
            return self.执行断言(node)
        
        if node_type == ASTNodeType.忽略错误执行:
            return self.执行忽略错误执行(node)
        
        # 导入
        if node_type == ASTNodeType.导入模块:
            return self.执行导入模块(node)
        
        if node_type == ASTNodeType.从模块导入函数:
            return self.执行从模块导入函数(node)
        
        # 内置函数
        if node_type == ASTNodeType.打印:
            return self.执行打印(node)
        
        if node_type == ASTNodeType.打印换行:
            return self.执行打印换行(node)
        
        if node_type == ASTNodeType.打印不换行:
            return self.执行打印不换行(node)
        
        if node_type == ASTNodeType.输入:
            return self.执行输入(node)
        
        if node_type == ASTNodeType.输入整数:
            return self.执行输入整数(node)
        
        if node_type == ASTNodeType.输入小数:
            return self.执行输入小数(node)
        
        if node_type == ASTNodeType.格式化文本:
            return self.执行格式化文本(node)
        
        if node_type == ASTNodeType.打印到文件:
            return self.执行打印到文件(node)
        
        if node_type == ASTNodeType.从文件读取:
            return self.执行从文件读取(node)
        
        if node_type == ASTNodeType.清空控制台:
            return self.执行清空控制台(node)
        
        # 类型转换
        if node_type == ASTNodeType.类型转换为整数:
            return self.执行类型转换为整数(node)
        
        if node_type == ASTNodeType.类型转换为小数:
            return self.执行类型转换为小数(node)
        
        if node_type == ASTNodeType.类型转换为文本:
            return self.执行类型转换为文本(node)
        
        if node_type == ASTNodeType.类型转换为列表:
            return self.执行类型转换为列表(node)
        
        if node_type == ASTNodeType.获取变量类型:
            return self.执行获取变量类型(node)
        
        # 判断函数
        if node_type == ASTNodeType.判断是否为空:
            return self.执行判断是否为空(node)
        
        if node_type == ASTNodeType.判断是否为真:
            return self.执行判断是否为真(node)
        
        if node_type == ASTNodeType.判断是否在列表中:
            return self.执行判断是否在列表中(node)
        
        if node_type == ASTNodeType.判断是否大于:
            return self.执行判断是否大于(node)
        
        if node_type == ASTNodeType.判断是否等于:
            return self.执行判断是否等于(node)
        
        if node_type == ASTNodeType.判断是否包含:
            return self.执行判断是否包含(node)
        
        # 文件操作
        if node_type == ASTNodeType.打开文件:
            return self.执行打开文件(node)
        
        if node_type == ASTNodeType.关闭文件:
            return self.执行关闭文件(node)
        
        if node_type == ASTNodeType.读取文件行:
            return self.执行读取文件行(node)
        
        if node_type == ASTNodeType.写入文件:
            return self.执行写入文件(node)
        
        if node_type == ASTNodeType.删除文件:
            return self.执行删除文件(node)
        
        if node_type == ASTNodeType.判断文件是否存在:
            return self.执行判断文件是否存在(node)
        
        if node_type == ASTNodeType.创建文件夹:
            return self.执行创建文件夹(node)
        
        if node_type == ASTNodeType.删除文件夹:
            return self.执行删除文件夹(node)
        
        if node_type == ASTNodeType.获取当前时间:
            return self.执行获取当前时间(node)
        
        if node_type == ASTNodeType.等待:
            return self.执行等待(node)
        
        # 数学运算
        if node_type == ASTNodeType.加法:
            return self.执行加法(node)
        
        if node_type == ASTNodeType.减法:
            return self.执行减法(node)
        
        if node_type == ASTNodeType.乘法:
            return self.执行乘法(node)
        
        if node_type == ASTNodeType.除法:
            return self.执行除法(node)
        
        if node_type == ASTNodeType.取余:
            return self.执行取余(node)
        
        if node_type == ASTNodeType.幂运算:
            return self.执行幂运算(node)
        
        if node_type == ASTNodeType.平方根:
            return self.执行平方根(node)
        
        if node_type == ASTNodeType.绝对值:
            return self.执行绝对值(node)
        
        # 逻辑运算
        if node_type == ASTNodeType.逻辑与:
            return self.执行逻辑与(node)
        
        if node_type == ASTNodeType.逻辑或:
            return self.执行逻辑或(node)
        
        # 高级功能
        if node_type == ASTNodeType.多线程执行:
            return self.执行多线程执行(node)
        
        if node_type == ASTNodeType.定时器:
            return self.执行定时器(node)
        
        if node_type == ASTNodeType.发送网络请求:
            return self.执行发送网络请求(node)
        
        if node_type == ASTNodeType.解析JSON文本:
            return self.执行解析JSON文本(node)
        
        if node_type == ASTNodeType.生成JSON文本:
            return self.执行生成JSON文本(node)
        
        if node_type == ASTNodeType.退出程序:
            return self.执行退出程序(node)
        
        if node_type == ASTNodeType.调试打印:
            return self.执行调试打印(node)
        
        # 表达式
        if node_type == ASTNodeType.二元运算:
            return self.执行二元运算
        
        if node_type == ASTNodeType.一元运算:
            return self.执行一元运算
        
        if node_type == ASTNodeType.字面量:
            return node.值
        
        if node_type == ASTNodeType.标识符:
            return self.获取变量(node.值)
        
        if node_type == ASTNodeType.列表字面量:
            return self.执行列表字面量
        
        if node_type == ASTNodeType.字典字面量:
            return self.执行字典字面量
        
        if node_type == ASTNodeType.集合字面量:
            return self.执行集合字面量
        
        if node_type == ASTNodeType.元组字面量:
            return self.执行元组字面量
        
        if node_type == ASTNodeType.索引访问:
            return self.执行索引访问
        
        if node_type == ASTNodeType.赋值表达式:
            return self.执行赋值表达式
        
        if node_type == ASTNodeType.复合赋值:
            return self.执行复合赋值
        
        if node_type == ASTNodeType.表达式语句:
            if node.子节点:
                return self.执行节点(node.子节点[0])
            return None
        
        if node_type == ASTNodeType.代码块:
            return self.执行代码块
        
        return None
    
    def 执行程序(self, node) -> Any:
        """执行程序节点"""
        result = None
        for child in node.子节点:
            result = self.执行节点(child)
        return result
    
    def 执行代码块(self, node) -> Any:
        """执行代码块"""
        result = None
        for child in node.子节点:
            result = self.执行节点(child)
        return result
    
    def 执行变量定义(self, node) -> None:
        """执行变量定义"""
        变量名 = node.属性["变量名"]
        值 = self.执行节点(node.子节点[0]) if node.子节点 else None
        self.设置变量(变量名, 值, "未知")
    
    def 执行整数定义(self, node)-> None:
        """执行整数定义"""
        变量名 = node.属性["变量名"]
        值 = self.执行节点(node.子节点[0]) if node.子节点 else 0
        self.设置变量(变量名, int(值), "整数")
    
    def 执行小数定义(self, node)-> None:
        """执行小数定义"""
        变量名 = node.属性["变量名"]
        值 = self.执行节点(node.子节点[0]) if node.子节点 else 0.0
        self.设置变量(变量名, float(值), "小数")
    
    def 执行文本定义(self, node)-> None:
        """执行文本定义"""
        变量名 = node.属性["变量名"]
        值 = self.执行节点(node.子节点[0]) if node.子节点 else ""
        self.设置变量(变量名, str(值), "文本")
    
    def 执行布尔定义(self, node)-> None:
        """执行布尔定义"""
        变量名 = node.属性["变量名"]
        值 = self.执行节点(node.子节点[0]) if node.子节点 else False
        self.设置变量(变量名, bool(值), "布尔")
    
    def 执行列表定义(self, node)-> None:
        """执行列表定义"""
        变量名 = node.属性["变量名"]
        值 = self.执行节点(node.子节点[0]) if node.子节点 else []
        self.设置变量(变量名, list(值) if 值 else [], "列表")
    
    def 执行字典定义(self, node)-> None:
        """执行字典定义"""
        变量名 = node.属性["变量名"]
        值 = self.执行节点(node.子节点[0]) if node.子节点 else {}
        self.设置变量(变量名, dict(值) if 值 else {}, "字典")
    
    def 执行集合定义(self, node)-> None:
        """执行集合定义"""
        变量名 = node.属性["变量名"]
        值 = self.执行节点(node.子节点[0]) if node.子节点 else set()
        self.设置变量(变量名, set(值) if 值 else set(), "集合")
    
    def 执行元组定义(self, node)-> None:
        """执行元组定义"""
        变量名 = node.属性["变量名"]
        值 = self.执行节点(node.子节点[0]) if node.子节点 else ()
        self.设置变量(变量名, tuple(值) if 值 else (), "元组")
    
    def 执行空值定义(self, node)-> None:
        """执行空值定义"""
        变量名 = node.属性["变量名"]
        self.设置变量(变量名, None, "空值")
    
    def 执行如果语句(self, node)-> Any:
        """执行如果语句"""
        if len(node.子节点) < 2:
            return None
        
        # 执行条件
        condition = self.执行节点(node.子节点[0])
        
        if condition:
            # 执行then块
            return self.执行节点(node.子节点[1])
        else:
            # 检查否则如果和否则
            for i in range(2, len(node.子节点)):
                child = node.子节点[i]
                if child.类型 == ASTNodeType.否则如果语句:
                    if len(child.子节点) >= 2:
                        elif_condition = self.执行节点(child.子节点[0])
                        if elif_condition:
                            return self.执行节点(child.子节点[1])
                elif child.类型 == ASTNodeType.否则语句:
                    if child.子节点:
                        return self.执行节点(child.子节点[0])
        
        return None
    
    def 执行循环N次(self, node)-> Any:
        """执行循环N次"""
        if len(node.子节点) < 2:
            return None
        
        count = self.执行节点(node.子节点[0])
        block = node.子节点[1]
        
        for _ in range(int(count)):
            try:
                self.执行节点(block)
            except ContinueException:
                continue
            except BreakException:
                break
        
        return None
    
    def 执行当循环(self)-> Any:
        """执行当循环"""
        if len(node.子节点) < 2:
            return None
        
        condition_node = node.子节点[0]
        block = node.子节点[1]
        
        while self.执行节点(condition_node):
            try:
                self.执行节点
            except ContinueException:
                continue
            except BreakException:
                break
        
        return None
    
    def 执行遍历循环(self)-> Any:
        """执行遍历循环"""
        if len(node.子节点) < 2:
            return None
        
        iterable = self.执行节点(node.子节点[0])
        element_var = node.属性.get("元素变量", "元素")
        block = node.子节点[1]
        
        for element in iterable:
            self.设置变量(element_var, element)
            try:
                self.执行节点
            except ContinueException:
                continue
            except BreakException:
                break
        
        return None
    
    def 执行无限循环(self) -> Any:
        """执行无限循环"""
        if not node.子节点:
            return None
        
        block = node.子节点[0]
        
        while True:
            try:
                self.执行节点
            except ContinueException:
                continue
            except BreakException:
                break
        
        return None
    
    def 执行循环直到(self)-> Any:
        """执行循环直到"""
        if len(node.子节点) < 2:
            return None
        
        condition_node = node.子节点[0]
        block = node.子节点[1]
        
        while True:
            try:
                self.执行节点
            except ContinueException:
                pass
            except BreakException:
                break
            
            if self.执行节点(condition_node):
                break
        
        return None
    
    def 执行枚举遍历(self) -> Any:
        """执行枚举遍历"""
        if not node.子节点(self):
            return None
        
        列表名 = node.属性.get("列表名")
        列表值 = self.获取变量(列表名) if 列表名 else []
        block = node.子节点[0]
        
        for index, element in enumerate(列表值):
            self.设置变量("索引", index)
            self.设置变量("元素", element)
            try:
                self.执行节点
            except ContinueException:
                continue
            except BreakException:
                break
        
        return None
    
    def 执行函数定义(self)-> None:
        """执行函数定义"""
        函数名 = node.属性["函数名"]
        参数列表 = node.属性.get("参数列表", [])
        默认值 = {}
        
        # 解析默认值
        for key, val_node in node.属性.get("默认值", {}).items():
            默认值[key] = self.执行节点(val_node)
        
        代码块 = node.子节点[0] if node.子节点 else None
        
        # 保存当前环境作为闭包
        闭包环境 = {}
        for var_name, var in self.当前作用域.items():
            闭包环境[var_name] = Variable(var.名称, var.值, var.类型)
        for var_name, var in self.global_vars.items():
            if var_name not in 闭包环境:
                闭包环境[var_name] = Variable(var.名称, var.值, var.类型)
        
        self.functions[函数名] = Function(
            名称=函数名,
            参数列表=参数列表,
            代码块=代码块,
            默认值=默认值,
            闭包环境=闭包环境
        )
    
    def 执行无返回值函数定义(self) -> None:
        """执行无返回值函数定义"""
        self.执行函数定义
    
    def 执行返回语句(self) -> None:
        """执行返回语句"""
        值 = None
        if node.子节点(self):
            值 = self.执行节点(node.子节点[0])
        raise ReturnValue(值)
    
    def 执行函数调用(self)-> Any:
        """执行函数调用"""
        函数名 = node.属性.get("函数名")
        参数值列表 = [self.执行节点(child) for child in node.子节点]
        
        # 检查是否是内置函数
        if 函数名 in self.functions:
            func = self.functions[函数名]
            
            # 创建新的局部作用域
            new_scope = {}
            
            # 复制闭包环境
            for var_name, var in func.闭包环境.items():
                new_scope[var_name] = Variable(var.名称, var.值, var.类型)
            
            # 绑定参数
            for i, param in enumerate(func.参数列表):
                if i < len(参数值列表):
                    new_scope[param] = Variable(param, 参数值列表[i])
                elif param in func.默认值:
                    new_scope[param] = Variable(param, func.默认值[param])
                else:
                    raise RuntimeError(
                        f"函数 '{函数名}' 缺少参数 '{param}'",
                        line=node.行号,
                        suggestion=f"请为函数 '{函数名}' 提供参数 '{param}'"
                    )
            
            # 压入新作用域
            self.local_var_stack.append(new_scope)
            
            try:
                # 执行函数体
                if func.代码块:
                    self.执行节点(func.代码块)
            except ReturnValue as rv:
                return rv.value
            finally:
                # 弹出作用域
                self.local_var_stack.pop()
            
            return None
        
        # 检查是否是Python内置函数
        if 函数名 in dir(__builtins__):
            try:
                return getattr(__builtins__, 函数名)(*参数值列表)
            except Exception as e:
                raise RuntimeError(
                    f"调用函数 '{函数名}' 时发生错误: {str(e)}",
                    line=node.行号,
                    suggestion="请检查函数参数是否正确"
                )
        
        raise RuntimeError(
            f"函数 '{函数名}' 未定义",
            line=node.行号,
            suggestion=f"请先定义函数 '{函数名}'"
        )
    
    def 执行调用函数(self) -> Any:
        """执行调用函数"""
        return self.执行函数调用
    
    def 执行类定义(self)-> None:
        """执行类定义"""
        类名 = node.属性["类名"]
        父类 = node.属性.get("父类")
        
        属性 = {}
        方法 = {}
        
        if node.子节点:
            block = node.子节点[0]
            for child in block.子节点:
                if child.类型 == ASTNodeType.变量定义:
                    属性[child.属性["变量名"]] = self.执行节点(child.子节点[0]) if child.子节点 else None
                elif child.类型 in (ASTNodeType.函数定义, ASTNodeType.无返回值函数定义):
                    方法名 = child.属性["函数名"]
                    参数列表 = child.属性.get("参数列表", [])
                    代码块 = child.子节点[0] if child.子节点 else None
                    方法[方法名] = Function(
                        名称=方法名,
                        参数列表=参数列表,
                        代码块=代码块
                    )
        
        self.classes[类名] = Class(
            名称=类名,
            属性=属性,
            方法=方法,
            父类=父类
        )
    
    def 执行创建对象(self) -> Any:
        """执行创建对象"""
        if not node.子节点(self):
            raise RuntimeError("创建对象需要类名", line=node.行号)
        
        类名节点 = node.子节点[0]
        if 类名节点.类型 == ASTNodeType.标识符:
            类名 = 类名节点.值
        else:
            类名 = self.执行节点(类名节点)
        
        if 类名 not in self.classes:
            raise RuntimeError(
                f"类 '{类名}' 未定义",
                line=node.行号,
                suggestion=f"请先定义类 '{类名}'"
            )
        
        cls = self.classes[类名]
        
        # 创建对象
        obj = Object(类名=类名, 属性=dict(cls.属性))
        
        # 调用构造函数（如果有）
        参数值列表 = [self.执行节点 for child in node.子节点[1:]]
        
        if "初始化" in cls.方法:
            构造函数 = cls.方法["初始化"]
            new_scope = {"自身": Variable("自身", obj)}
            
            for i, param in enumerate(构造函数.参数列表):
                if param != "自身" and i < len(参数值列表):
                    new_scope[param] = Variable(param, 参数值列表[i])
            
            self.local_var_stack.append(new_scope)
            try:
                if 构造函数.代码块:
                    self.执行节点(构造函数.代码块)
            except ReturnValue:
                pass
            finally:
                self.local_var_stack.pop()
        
        return obj
    
    def 执行继承类(self) -> None:
        """执行继承类"""
        # 继承类在类定义时处理
        pass
    
    def 执行属性访问(self)-> Any:
        """执行属性访问"""
        对象名 = node.属性.get("对象名")
        属性名 = node.属性.get("属性名")
        
        if 对象名:
            obj = self.获取变量(对象名)
            
            if isinstance(obj, Object):
                if 属性名 in obj.属性:
                    return obj.属性[属性名]
                else:
                    raise RuntimeError(
                        f"对象 '{对象名}' 没有属性 '{属性名}'",
                        line=node.行号,
                        suggestion=f"请检查属性名是否正确"
                    )
            elif isinstance(obj, dict):
                return obj.get(属性名)
            else:
                return getattr(obj, 属性名, None)
        
        return None
    
    def 执行方法调用(self)-> Any:
        """执行方法调用"""
        对象名 = node.属性.get("对象名")
        方法名 = node.属性.get("方法名")
        参数值列表 = [self.执行节点(child) for child in node.子节点]
        
        if 对象名:
            obj = self.获取变量(对象名)
            
            if isinstance(obj, Object):
                if 方法名 in self.classes.get(obj.类名, Class("", {}, {})).方法:
                    方法 = self.classes[obj.类名].方法[方法名]
                    new_scope = {"自身": Variable("自身", obj)}
                    
                    for i, param in enumerate(方法.参数列表):
                        if param != "自身" and i < len(参数值列表):
                            new_scope[param] = Variable(param, 参数值列表[i])
                    
                    self.local_var_stack.append(new_scope)
                    try:
                        if 方法.代码块:
                            self.执行节点(方法.代码块)
                    except ReturnValue as rv:
                        return rv.value
                    finally:
                        self.local_var_stack.pop()
                else:
                    raise RuntimeError(
                        f"对象 '{对象名}' 没有方法 '{方法名}'",
                        line=node.行号
                    )
            elif isinstance(obj, list):
                if 方法名 == "添加":
                    obj.extend(参数值列表)
                elif 方法名 == "移除" and 参数值列表:
                    if 参数值列表[0] in obj:
                        obj.remove(参数值列表[0])
                elif 方法名 == "弹出" and 参数值列表:
                    return obj.pop(int(参数值列表[0])) if 参数值列表 else obj.pop()
                elif 方法名 == "长度":
                    return len(obj)
                elif 方法名 == "排序":
                    obj.sort()
                elif 方法名 == "反转":
                    obj.reverse()
            elif isinstance(obj, dict):
                if 方法名 == "获取":
                    return obj.get(参数值列表[0], 参数值列表[1] if len(参数值列表) > 1 else None)
                elif 方法名 == "键列表":
                    return list(obj.keys())
                elif 方法名 == "值列表":
                    return list(obj.values())
                elif 方法名 == "删除" and 参数值列表:
                    del obj[参数值列表[0]]
            elif isinstance(obj, str):
                if 方法名 == "长度":
                    return len(obj)
                elif 方法名 == "分割" and 参数值列表:
                    return obj.split(参数值列表[0])
                elif 方法名 == "替换" and len(参数值列表) >= 2:
                    return obj.replace(参数值列表[0], 参数值列表[1])
                elif 方法名 == "大写":
                    return obj.upper()
                elif 方法名 == "小写":
                    return obj.lower()
                elif 方法名 == "去除空白":
                    return obj.strip()
        
        return None
    
    def 执行尝试执行(self) -> Any:
        """执行尝试执行"""
        if not node.子节点(self):
            return None
        
        try_block = node.子节点[0]
        catch_block = None
        finally_block = None
        
        for i in range(1, len(node.子节点)):
            child = node.子节点[i]
            if child.类型 == ASTNodeType.捕获错误:
                catch_block = child
            elif child.类型 == ASTNodeType.最终执行:
                finally_block = child
        
        try:
            return self.执行节点(try_block)
        except Exception as e:
            if catch_block:
                错误类型 = catch_block.属性.get("错误类型")
                if 错误类型 is None or 错误类型 == type(e).__name__:
                    self.设置变量("错误信息", str(e))
                    return self.执行节点(catch_block.子节点[0]) if catch_block.子节点 else None
                else:
                    raise
            else:
                raise
        finally:
            if finally_block:
                self.执行节点(finally_block.子节点[0]) if finally_block.子节点 else None
    
    def 执行主动抛出错误(self) -> None:
        """执行主动抛出错误"""
        if node.子节点(self):
            错误信息 = self.执行节点(node.子节点[0])
            raise RuntimeError(str(错误信息), line=node.行号)
        raise RuntimeError("主动抛出错误", line=node.行号)
    
    def 执行断言(self) -> None:
        """执行断言"""
        if not node.子节点(self):
            return
        
        条件 = self.执行节点(node.子节点[0])
        错误信息 = "断言失败"
        
        if len(node.子节点) > 1:
            错误信息 = self.执行节点(node.子节点[1])
        
        if not 条件:
            raise RuntimeError(str(错误信息), line=node.行号, suggestion="请检查断言条件")
    
    def 执行忽略错误执行(self) -> Any:
        """执行忽略错误执行"""
        if not node.子节点:
            return None
        
        try:
            return self.执行节点(node.子节点[0])
        except Exception:
            return None
    
    def 执行导入模块(self)-> None:
        """执行导入模块"""
        模块名 = node.属性.get("模块名")
        if 模块名:
            try:
                module = __import__(模块名)
                self.imported_modules[模块名] = module
                self.设置变量(模块名, module)
            except ImportError:
                raise RuntimeError(
                    f"无法导入模块 '{模块名}'",
                    line=node.行号,
                    suggestion=f"请确保模块 '{模块名}' 已安装"
                )
    
    def 执行从模块导入函数(self)-> None:
        """执行从模块导入函数"""
        模块名 = node.属性.get("模块名")
        函数名 = node.属性.get("函数名")
        
        if 模块名 and 函数名:
            try:
                module = __import__(模块名)
                func = getattr(module, 函数名)
                self.设置变量(函数名, func)
            except (ImportError, AttributeError):
                raise RuntimeError(
                    f"无法从模块 '{模块名}' 导入函数 '{函数名}'",
                    line=node.行号
                )
    
    # ==================== 内置函数实现 ====================
    
    def 执行打印(self, node)-> None:
        """执行打印"""
        参数值列表 = [self.执行节点(child) for child in node.子节点]
        输出内容 = " ".join(str(arg) for arg in 参数值列表)
        self.output_callback(输出内容)
    
    def 执行打印换行(self, node)-> None:
        """执行打印换行"""
        self.output_callback("")
    
    def 执行打印不换行(self, node) -> None:
        """执行打印不换行"""
        if node.子节点:
            内容 = self.执行节点(node.子节点[0])
            self.output_callback(str(内容))
    
    def 执行输入(self) -> str:
        """执行输入"""
        提示文本 = ""
        if node.子节点(self):
            提示文本 = self.执行节点(node.子节点[0])
        return self.input_callback(str(提示文本))
    
    def 执行输入整数(self) -> int:
        """执行输入整数"""
        提示文本 = ""
        if node.子节点(self):
            提示文本 = self.执行节点(node.子节点[0])
        值 = self.input_callback(str(提示文本))
        try:
            return int(值)
        except ValueError:
            raise RuntimeError(
                f"输入的值 '{值}' 不是有效的整数",
                line=node.行号,
                suggestion="请输入一个整数"
            )
    
    def 执行输入小数(self) -> float:
        """执行输入小数"""
        提示文本 = ""
        if node.子节点(self):
            提示文本 = self.执行节点(node.子节点[0])
        值 = self.input_callback(str(提示文本))
        try:
            return float(值)
        except ValueError:
            raise RuntimeError(
                f"输入的值 '{值}' 不是有效的小数",
                line=node.行号,
                suggestion="请输入一个小数"
            )
    
    def 执行格式化文本(self) -> str:
        """执行格式化文本"""
        if not node.子节点(self):
            return ""
        
        模板 = self.执行节点(node.子节点[0])
        参数列表 = [self.执行节点 for child in node.子节点[1:]]
        
        try:
            return str(模板).format(*参数列表)
        except Exception as e:
            raise RuntimeError(
                f"格式化文本失败: {str(e)}",
                line=node.行号,
                suggestion="请检查模板格式是否正确"
            )
    
    def 执行打印到文件(self)-> None:
        """执行打印到文件"""
        if len(node.子节点) < 2:
            raise RuntimeError("打印到文件需要文件路径和内容", line=node.行号)
        
        文件路径 = self.执行节点(node.子节点[0])
        内容 = self.执行节点(node.子节点[1])
        
        try:
            with open(文件路径, "w", encoding="utf-8") as f:
                f.write(str(内容))
        except Exception as e:
            raise RuntimeError(
                f"写入文件失败: {str(e)}",
                line=node.行号,
                suggestion="请检查文件路径是否正确"
            )
    
    def 执行从文件读取(self) -> str:
        """执行从文件读取"""
        if not node.子节点(self):
            raise RuntimeError("从文件读取需要文件路径", line=node.行号)
        
        文件路径 = self.执行节点(node.子节点[0])
        
        try:
            with open(文件路径, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            raise RuntimeError(
                f"读取文件失败: {str(e)}",
                line=node.行号,
                suggestion="请检查文件是否存在"
            )
    
    def 执行清空控制台(self)-> None:
        """执行清空控制台"""
        os.system("cls" if os.name == "nt" else "clear")
    
    def 执行类型转换为整数(self) -> int:
        """执行类型转换为整数"""
        if not node.子节点(self):
            return 0
        值 = self.执行节点(node.子节点[0])
        try:
            return int(值)
        except Exception:
            raise RuntimeError(
                f"无法将 '{值}' 转换为整数",
                line=node.行号,
                suggestion="请确保值可以转换为整数"
            )
    
    def 执行类型转换为小数(self) -> float:
        """执行类型转换为小数"""
        if not node.子节点(self):
            return 0.0
        值 = self.执行节点(node.子节点[0])
        try:
            return float(值)
        except Exception:
            raise RuntimeError(
                f"无法将 '{值}' 转换为小数",
                line=node.行号,
                suggestion="请确保值可以转换为小数"
            )
    
    def 执行类型转换为文本(self) -> str:
        """执行类型转换为文本"""
        if not node.子节点(self):
            return ""
        值 = self.执行节点(node.子节点[0])
        return str(值)
    
    def 执行类型转换为列表(self) -> list:
        """执行类型转换为列表"""
        if not node.子节点(self):
            return []
        值 = self.执行节点(node.子节点[0])
        try:
            return list(值)
        except Exception:
            raise RuntimeError(
                f"无法将 '{值}' 转换为列表",
                line=node.行号,
                suggestion="请确保值可以转换为列表"
            )
    
    def 执行获取变量类型(self) -> str:
        """执行获取变量类型"""
        if not node.子节点(self):
            return "未知"
        值 = self.执行节点(node.子节点[0])
        类型映射 = {
            int: "整数",
            float: "小数",
            str: "文本",
            bool: "布尔",
            list: "列表",
            dict: "字典",
            set: "集合",
            tuple: "元组",
            type(None): "空值",
        }
        return 类型映射.get(type(值), type(值).__name__)
    
    def 执行判断是否为空(self) -> bool:
        """执行判断是否为空"""
        if not node.子节点(self):
            return True
        值 = self.执行节点(node.子节点[0])
        return 值 is None or 值 == "" or 值 == [] or 值 == {} or 值 == set()
    
    def 执行判断是否为真(self) -> bool:
        """执行判断是否为真"""
        if not node.子节点(self):
            return False
        值 = self.执行节点(node.子节点[0])
        return bool(值)
    
    def 执行判断是否在列表中(self)-> bool:
        """执行判断是否在列表中"""
        if len(node.子节点) < 2:
            return False
        元素 = self.执行节点(node.子节点[0])
        列表值 = self.执行节点(node.子节点[1])
        return 元素 in 列表值
    
    def 执行判断是否大于(self)-> bool:
        """执行判断是否大于"""
        if len(node.子节点) < 2:
            return False
        值1 = self.执行节点(node.子节点[0])
        值2 = self.执行节点(node.子节点[1])
        return 值1 > 值2
    
    def 执行判断是否等于(self)-> bool:
        """执行判断是否等于"""
        if len(node.子节点) < 2:
            return False
        值1 = self.执行节点(node.子节点[0])
        值2 = self.执行节点(node.子节点[1])
        return 值1 == 值2
    
    def 执行判断是否包含(self)-> bool:
        """执行判断是否包含"""
        if len(node.子节点) < 2:
            return False
        文本 = self.执行节点(node.子节点[0])
        子文本 = self.执行节点(node.子节点[1])
        return str(子文本) in str(文本)
    
    def 执行打开文件(self)-> Any:
        """执行打开文件"""
        if len(node.子节点) < 2:
            raise RuntimeError("打开文件需要文件路径和模式", line=node.行号)
        
        文件路径 = self.执行节点(node.子节点[0])
        模式 = self.执行节点(node.子节点[1])
        
        try:
            return open(文件路径, 模式, encoding="utf-8")
        except Exception as e:
            raise RuntimeError(
                f"打开文件失败: {str(e)}",
                line=node.行号,
                suggestion="请检查文件路径是否正确"
            )
    
    def 执行关闭文件(self) -> None:
        """执行关闭文件"""
        if not node.子节点(self):
            return
        文件对象 = self.执行节点(node.子节点[0])
        try:
            文件对象.close()
        except Exception:
            pass
    
    def 执行读取文件行(self) -> str:
        """执行读取文件行"""
        if not node.子节点(self):
            return ""
        文件对象 = self.执行节点(node.子节点[0])
        try:
            return 文件对象.readline()
        except Exception as e:
            raise RuntimeError(
                f"读取文件行失败: {str(e)}",
                line=node.行号
            )
    
    def 执行写入文件(self)-> None:
        """执行写入文件"""
        if len(node.子节点) < 2:
            raise RuntimeError("写入文件需要文件对象和内容", line=node.行号)
        
        文件对象 = self.执行节点(node.子节点[0])
        内容 = self.执行节点(node.子节点[1])
        
        try:
            文件对象.write(str(内容))
        except Exception as e:
            raise RuntimeError(
                f"写入文件失败: {str(e)}",
                line=node.行号
            )
    
    def 执行删除文件(self) -> None:
        """执行删除文件"""
        if not node.子节点(self):
            return
        文件路径 = self.执行节点(node.子节点[0])
        try:
            os.remove(文件路径)
        except Exception as e:
            raise RuntimeError(
                f"删除文件失败: {str(e)}",
                line=node.行号,
                suggestion="请检查文件是否存在"
            )
    
    def 执行判断文件是否存在(self) -> bool:
        """执行判断文件是否存在"""
        if not node.子节点(self):
            return False
        文件路径 = self.执行节点(node.子节点[0])
        return os.path.exists(文件路径)
    
    def 执行创建文件夹(self) -> None:
        """执行创建文件夹"""
        if not node.子节点(self):
            return
        文件夹路径 = self.执行节点(node.子节点[0])
        try:
            os.makedirs(文件夹路径, exist_ok=True)
        except Exception as e:
            raise RuntimeError(
                f"创建文件夹失败: {str(e)}",
                line=node.行号
            )
    
    def 执行删除文件夹(self) -> None:
        """执行删除文件夹"""
        if not node.子节点(self):
            return
        文件夹路径 = self.执行节点(node.子节点[0])
        try:
            os.rmdir(文件夹路径)
        except Exception as e:
            raise RuntimeError(
                f"删除文件夹失败: {str(e)}",
                line=node.行号,
                suggestion="请确保文件夹为空"
            )
    
    def 执行获取当前时间(self)-> str:
        """执行获取当前时间"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def 执行等待(self) -> None:
        """执行等待"""
        if not node.子节点(self):
            return
        秒数 = self.执行节点(node.子节点[0])
        time.sleep(float(秒数))
    
    def 执行加法(self)-> Any:
        """执行加法"""
        if len(node.子节点) < 2:
            return 0
        值1 = self.执行节点(node.子节点[0])
        值2 = self.执行节点(node.子节点[1])
        return 值1 + 值2
    
    def 执行减法(self)-> Any:
        """执行减法"""
        if len(node.子节点) < 2:
            return 0
        值1 = self.执行节点(node.子节点[0])
        值2 = self.执行节点(node.子节点[1])
        return 值1 - 值2
    
    def 执行乘法(self)-> Any:
        """执行乘法"""
        if len(node.子节点) < 2:
            return 0
        值1 = self.执行节点(node.子节点[0])
        值2 = self.执行节点(node.子节点[1])
        return 值1 * 值2
    
    def 执行除法(self)-> Any:
        """执行除法"""
        if len(node.子节点) < 2:
            return 0
        值1 = self.执行节点(node.子节点[0])
        值2 = self.执行节点(node.子节点[1])
        if 值2 == 0:
            raise RuntimeError(
                "除数不能为零",
                line=node.行号,
                suggestion="请确保除数不为零"
            )
        return 值1 / 值2
    
    def 执行取余(self)-> Any:
        """执行取余"""
        if len(node.子节点) < 2:
            return 0
        值1 = self.执行节点(node.子节点[0])
        值2 = self.执行节点(node.子节点[1])
        if 值2 == 0:
            raise RuntimeError(
                "取余运算的除数不能为零",
                line=node.行号
            )
        return 值1 % 值2
    
    def 执行幂运算(self)-> Any:
        """执行幂运算"""
        if len(node.子节点) < 2:
            return 0
        底数 = self.执行节点(node.子节点[0])
        指数 = self.执行节点(node.子节点[1])
        return 底数 ** 指数
    
    def 执行平方根(self) -> float:
        """执行平方根"""
        if not node.子节点(self):
            return 0
        值 = self.执行节点(node.子节点[0])
        if 值 < 0:
            raise RuntimeError(
                "不能对负数求平方根",
                line=node.行号,
                suggestion="请确保值为非负数"
            )
        return math.sqrt(值)
    
    def 执行绝对值(self) -> Any:
        """执行绝对值"""
        if not node.子节点(self):
            return 0
        值 = self.执行节点(node.子节点[0])
        return abs(值)
    
    def 执行逻辑与(self)-> bool:
        """执行逻辑与"""
        if len(node.子节点) < 2:
            return False
        值1 = self.执行节点(node.子节点[0])
        值2 = self.执行节点(node.子节点[1])
        return bool(值1) and bool(值2)
    
    def 执行逻辑或(self)-> bool:
        """执行逻辑或"""
        if len(node.子节点) < 2:
            return False
        值1 = self.执行节点(node.子节点[0])
        值2 = self.执行节点(node.子节点[1])
        return bool(值1) or bool(值2)
    
    def 执行多线程执行(self)-> Any:
        """执行多线程执行"""
        if len(node.子节点) < 2:
            return None
        
        函数名节点 = node.子节点[0]
        if 函数名节点.类型 == ASTNodeType.标识符:
            函数名 = 函数名节点.值
        else:
            函数名 = self.执行节点(函数名节点)
        
        参数值列表 = [self.执行节点(child) for child in node.子节点[1:]]
        
        def 线程函数():
            if 函数名 in self.functions:
                func = self.functions[函数名]
                new_scope = dict(func.闭包环境)
                for i, param in enumerate(func.参数列表):
                    if i < len(参数值列表):
                        new_scope[param] = Variable(param, 参数值列表[i])
                self.local_var_stack.append(new_scope)
                try:
                    if func.代码块:
                        self.执行节点(func.代码块)
                except ReturnValue:
                    pass
                finally:
                    self.local_var_stack.pop()
        
        thread = threading.Thread(target=线程函数)
        thread.start()
        return thread
    
    def 执行定时器(self)-> Any:
        """执行定时器"""
        if len(node.子节点) < 2:
            return None
        
        秒数 = self.执行节点(node.子节点[0])
        函数名节点 = node.子节点[1]
        
        if 函数名节点.类型 == ASTNodeType.标识符:
            函数名 = 函数名节点.值
        else:
            函数名 = self.执行节点(函数名节点)
        
        def 定时器函数(self):
            time.sleep(float(秒数))
            if 函数名 in self.functions:
                func = self.functions[函数名]
                self.local_var_stack.append(dict(func.闭包环境))
                try:
                    if func.代码块:
                        self.执行节点(func.代码块)
                except ReturnValue:
                    pass
                finally:
                    self.local_var_stack.pop()
        
        thread = threading.Thread(target=定时器函数)
        thread.start()
        return thread
    
    def 执行发送网络请求(self) -> str:
        """执行发送网络请求"""
        if not node.子节点(self):
            return ""
        
        URL = self.执行节点(node.子节点[0])
        
        try:
            import requests
            response = requests.get(URL, timeout=10)
            return response.text
        except ImportError:
            raise RuntimeError(
                "需要安装 requests 库才能发送网络请求",
                line=node.行号,
                suggestion="请运行: pip install requests"
            )
        except Exception as e:
            raise RuntimeError(
                f"发送网络请求失败: {str(e)}",
                line=node.行号
            )
    
    def 执行解析JSON文本(self) -> Any:
        """执行解析JSON文本"""
        if not node.子节点(self):
            return None
        文本 = self.执行节点(node.子节点[0])
        try:
            return json.loads(文本)
        except Exception as e:
            raise RuntimeError(
                f"解析JSON失败: {str(e)}",
                line=node.行号,
                suggestion="请确保文本是有效的JSON格式"
            )
    
    def 执行生成JSON文本(self) -> str:
        """执行生成JSON文本"""
        if not node.子节点(self):
            return "{}"
        数据 = self.执行节点(node.子节点[0])
        try:
            return json.dumps(数据, ensure_ascii=False, indent=2)
        except Exception as e:
            raise RuntimeError(
                f"生成JSON失败: {str(e)}",
                line=node.行号
            )
    
    def 执行退出程序(self) -> None:
        """执行退出程序"""
        退出码 = 0
        if node.子节点(self):
            退出码 = self.执行节点(node.子节点[0])
        sys.exit(int(退出码))
    
    def 执行调试打印(self) -> None:
        """执行调试打印"""
        if not node.子节点:
            return
        
        变量名节点 = node.子节点[0]
        if 变量名节点.类型 == ASTNodeType.标识符(self):
            变量名 = 变量名节点.值
            值 = self.获取变量(变量名)
            变量类型 = type(值).__name__
            self.output_callback(f"[调试] 变量名: {变量名}, 类型: {变量类型}, 值: {值}")
        else:
            值 = self.执行节点(变量名节点)
            self.output_callback(f"[调试] 值: {值}, 类型: {type(值).__name__}")
    
    # ==================== 表达式执行 ====================
    
    def 执行二元运算(self)-> Any:
        """执行二元运算"""
        if len(node.子节点) < 2:
            return None
        
        左值 = self.执行节点(node.子节点[0])
        右值 = self.执行节点(node.子节点[1])
        运算符 = node.属性.get("运算符", "")
        
        try:
            if 运算符 == "+":
                return 左值 + 右值
            elif 运算符 == "-":
                return 左值 - 右值
            elif 运算符 == "*":
                return 左值 * 右值
            elif 运算符 == "/":
                if 右值 == 0:
                    raise RuntimeError("除数不能为零", line=node.行号)
                return 左值 / 右值
            elif 运算符 == "%":
                if 右值 == 0:
                    raise RuntimeError("取余运算的除数不能为零", line=node.行号)
                return 左值 % 右值
            elif 运算符 == "**":
                return 左值 ** 右值
            elif 运算符 == "==":
                return 左值 == 右值
            elif 运算符 == "!=":
                return 左值 != 右值
            elif 运算符 == ">":
                return 左值 > 右值
            elif 运算符 == "<":
                return 左值 < 右值
            elif 运算符 == ">=":
                return 左值 >= 右值
            elif 运算符 == "<=":
                return 左值 <= 右值
            elif 运算符 == "与":
                return bool(左值) and bool(右值)
            elif 运算符 == "或":
                return bool(左值) or bool(右值)
        except Exception as e:
            raise RuntimeError(
                f"运算错误: {str(e)}",
                line=node.行号,
                suggestion="请检查运算符和操作数类型是否匹配"
            )
        
        return None
    
    def 执行一元运算(self) -> Any:
        """执行一元运算"""
        if not node.子节点(self):
            return None
        
        值 = self.执行节点(node.子节点[0])
        运算符 = node.属性.get("运算符", "")
        
        if 运算符 == "-":
            return -值
        elif 运算符 == "非":
            return not 值
        
        return 值
    
    def 执行列表字面量(self) -> list:
        """执行列表字面量"""
        return [self.执行节点(child) for child in node.子节点]
    
    def 执行字典字面量(self) -> dict:
        """执行字典字面量"""
        result = {}
        for pair in node.子节点:
            if len(pair.子节点) >= 2:
                key = self.执行节点(pair.子节点[0])
                value = self.执行节点(pair.子节点[1])
                result[key] = value
        return result
    
    def 执行集合字面量(self) -> set:
        """执行集合字面量"""
        return {self.执行节点 for child in node.子节点}
    
    def 执行元组字面量(self)-> tuple:
        """执行元组字面量"""
        return tuple(self.执行节点 for child in node.子节点)
    
    def 执行索引访问(self)-> Any:
        """执行索引访问"""
        if len(node.子节点) < 2:
            return None
        
        对象 = self.执行节点(node.子节点[0])
        索引 = self.执行节点(node.子节点[1])
        
        try:
            return 对象[索引]
        except (IndexError, KeyError) as e:
            raise RuntimeError(
                f"索引访问错误: {str(e)}",
                line=node.行号,
                suggestion="请检查索引是否在有效范围内"
            )
    
    def 执行赋值表达式(self)-> Any:
        """执行赋值表达式"""
        变量名 = node.属性.get("变量名")
        值 = self.执行节点(node.子节点[0]) if node.子节点 else None
        self.设置变量(变量名, 值)
        return 值
    
    def 执行复合赋值(self)-> Any:
        """执行复合赋值"""
        变量名 = node.属性.get("变量名")
        运算符 = node.属性.get("运算符")
        值 = self.执行节点(node.子节点[0]) if node.子节点 else None
        
        当前值 = self.获取变量(变量名)
        
        if 运算符 == "+=":
            新值 = 当前值 + 值
        elif 运算符 == "-=":
            新值 = 当前值 - 值
        elif 运算符 == "*=":
            新值 = 当前值 * 值
        elif 运算符 == "/=":
            if 值 == 0:
                raise RuntimeError("除数不能为零", line=node.行号)
            新值 = 当前值 / 值
        else:
            新值 = 值
        
        self.设置变量(变量名, 新值)
        return 新值


def 执行代码(ast: ASTNode, output_callback=None, input_callback=None) -> tuple:
    """执行AST
    
    Args:
        ast: AST根节点
        output_callback: 输出回调函数
        input_callback: 输入回调函数
        
    Returns:
        (执行结果, 错误信息) 元组
    """
    try:
        executor = Executor(output_callback, input_callback)
        result = executor.执行
        return result, None
    except RuntimeError as e:
        return None, str(e)
    except Exception as e:
        return None, f"执行时发生未知错误: {str(e)}"


if __name__ == "__main__":
    # 测试代码
    from lexer import 词法分析
    from parser import 语法分析
    from ast_optimizer import 优化AST
    
    test_code = '''
定义 变量 = 10
整数 数字 = 5
文本 消息 = "你好，世界！"

如果 数字 > 3 那么:
    打印("数字大于3")
否则:
    打印("数字不大于3")

循环 3 次:
    打印("循环中")

函数 计算和(参数1, 参数2):
    返回 参数1 + 参数2

结果 = 计算和(10, 20)
打印("计算结果:", 结果)
'''
    
    tokens, error = 词法分析(test_code)
    if error:
        print(f"词法错误: {error}")
    else:
        ast, error = 语法分析
        if error:
            print(f"语法错误: {error}")
        else:
            optimized = 优化AST
            result, error = 执行代码
            if error:
                print(f"运行错误: {error}")
            else:
                print(f"执行完成，结果: {result}")
