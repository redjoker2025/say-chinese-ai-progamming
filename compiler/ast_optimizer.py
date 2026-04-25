# -*- coding: utf-8 -*-
"""
说人话AI编程 - AST优化器
负责对抽象语法树进行优化，包括常量折叠、死代码消除等
"""

from typing import Optional, Set, Dict, Any
from .parser import ASTNode, ASTNodeType


class ASTOptimizer:
    """AST优化器"""
    
    def __init__(self):
        """初始化优化器"""
        self.optimization_count = 0  # 优化次数统计
        self.removed_dead_code = 0  # 删除的死代码数量
    
    def 优化(self, ast: ASTNode) -> ASTNode:
        """执行所有优化
        
        Args:
            ast: AST根节点
            
        Returns:
            优化后的AST
        """
        self.optimization_count = 0
        self.removed_dead_code = 0
        
        # 多轮优化直到无法再优化
        changed = True
        while changed:
            changed = False
            
            # 常量折叠
            new_ast = self.常量折叠
            if self.optimization_count > 0:
                changed = True
            
            # 死代码消除
            new_ast = self.死代码消除
            if self.removed_dead_code > 0:
                changed = True
            
            # 代码简化
            new_ast = self.代码简化
            
            ast = new_ast
        
        return ast
    
    def 常量折叠(self, node: ASTNode) -> ASTNode:
        """常量折叠优化
        
        将编译时可计算的常量表达式直接计算结果
        """
        if node is None:
            return node
        
        # 递归处理子节点
        new_children = []
        for child in node.子节点:
            optimized_child = self.常量折叠
            new_children.append(optimized_child)
        node.子节点 = new_children
        
        # 处理二元运算
        if node.类型 == ASTNodeType.二元运算:
            return self.折叠二元运算
        
        # 处理一元运算
        if node.类型 == ASTNodeType.一元运算:
            return self.折叠一元运算
        
        return node
    
    def 折叠二元运算(self, node: ASTNode) -> ASTNode:
        """折叠二元运算"""
        if len(node.子节点) < 2:
            return node
        
        left = node.子节点[0]
        right = node.子节点[1]
        op = node.属性.get("运算符", "")
        
        # 检查是否都是常量
        if left.类型 == ASTNodeType.字面量 and right.类型 == ASTNodeType.字面量:
            left_val = left.值
            right_val = right.值
            
            try:
                result = None
                
                # 算术运算
                if op == "+":
                    result = left_val + right_val
                elif op == "-":
                    result = left_val - right_val
                elif op == "*":
                    result = left_val * right_val
                elif op == "/":
                    if right_val != 0:
                        result = left_val / right_val
                elif op == "%":
                    if right_val != 0:
                        result = left_val % right_val
                elif op == "**":
                    result = left_val ** right_val
                
                # 比较运算
                elif op == "==":
                    result = left_val == right_val
                elif op == "!=":
                    result = left_val != right_val
                elif op == ">":
                    result = left_val > right_val
                elif op == "<":
                    result = left_val < right_val
                elif op == ">=":
                    result = left_val >= right_val
                elif op == "<=":
                    result = left_val <= right_val
                
                # 逻辑运算
                elif op == "与":
                    result = left_val and right_val
                elif op == "或":
                    result = left_val or right_val
                
                if result is not None:
                    self.optimization_count += 1
                    return ASTNode(
                        ASTNodeType.字面量,
                        值=result,
                        行号=node.行号,
                        列号=node.列号
                    )
            except Exception:
                pass
        
        return node
    
    def 折叠一元运算(self, node: ASTNode) -> ASTNode:
        """折叠一元运算"""
        if len(node.子节点) < 1:
            return node
        
        operand = node.子节点[0]
        op = node.属性.get("运算符", "")
        
        if operand.类型 == ASTNodeType.字面量:
            val = operand.值
            
            try:
                result = None
                
                if op == "-":
                    result = -val
                elif op == "非":
                    result = not val
                
                if result is not None:
                    self.optimization_count += 1
                    return ASTNode(
                        ASTNodeType.字面量,
                        值=result,
                        行号=node.行号,
                        列号=node.列号
                    )
            except Exception:
                pass
        
        return node
    
    def 死代码消除(self, node: ASTNode) -> ASTNode:
        """死代码消除
        
        删除永远不会执行的代码
        """
        if node is None:
            return node
        
        # 处理程序节点
        if node.类型 == ASTNodeType.程序:
            new_children = []
            for child in node.子节点:
                optimized = self.死代码消除
                if optimized is not None:
                    new_children.append(optimized)
            node.子节点 = new_children
            return node
        
        # 处理代码块
        if node.类型 == ASTNodeType.代码块:
            new_children = []
            for child in node.子节点:
                optimized = self.死代码消除
                if optimized is not None:
                    new_children.append(optimized)
            node.子节点 = new_children
            return node
        
        # 处理条件语句
        if node.类型 == ASTNodeType.如果语句:
            return self.优化如果语句
        
        # 处理循环语句
        if node.类型 == ASTNodeType.循环N次:
            return self.优化循环N次
        
        if node.类型 == ASTNodeType.当循环:
            return self.优化当循环
        
        return node
    
    def 优化如果语句(self, node: ASTNode) -> ASTNode:
        """优化如果语句"""
        if len(node.子节点) < 2:
            return node
        
        condition = node.子节点[0]
        
        # 如果条件是常量
        if condition.类型 == ASTNodeType.字面量:
            cond_val = condition.值
            
            if cond_val:
                # 条件永远为真，只保留then块
                self.removed_dead_code += 1
                return node.子节点[1]  # then块
            else:
                # 条件永远为假，检查是否有else块
                if len(node.子节点) > 2:
                    for child in node.子节点[2:]:
                        if child.类型 == ASTNodeType.否则语句:
                            if child.子节点:
                                self.removed_dead_code += 1
                                return child.子节点[0]
                self.removed_dead_code += 1
                return None
        
        # 递归优化子节点
        new_children = []
        for child in node.子节点:
            optimized = self.死代码消除
            if optimized is not None:
                new_children.append(optimized)
        node.子节点 = new_children
        
        return node
    
    def 优化循环N次(self, node: ASTNode) -> ASTNode:
        """优化循环N次语句"""
        if len(node.子节点) < 2:
            return node
        
        count = node.子节点[0]
        
        # 如果循环次数是常量且为0
        if count.类型 == ASTNodeType.字面量 and count.值 == 0:
            self.removed_dead_code += 1
            return None
        
        # 递归优化子节点
        new_children = []
        for child in node.子节点:
            optimized = self.死代码消除
            if optimized is not None:
                new_children.append(optimized)
        node.子节点 = new_children
        
        return node
    
    def 优化当循环(self, node: ASTNode) -> ASTNode:
        """优化当循环语句"""
        if len(node.子节点) < 2:
            return node
        
        condition = node.子节点[0]
        
        # 如果条件永远为假
        if condition.类型 == ASTNodeType.字面量 and not condition.值:
            self.removed_dead_code += 1
            return None
        
        # 递归优化子节点
        new_children = []
        for child in node.子节点:
            optimized = self.死代码消除
            if optimized is not None:
                new_children.append(optimized)
        node.子节点 = new_children
        
        return node
    
    def 代码简化(self, node: ASTNode) -> ASTNode:
        """代码简化
        
        简化复杂的表达式和语句
        """
        if node is None:
            return node
        
        # 递归处理子节点
        new_children = []
        for child in node.子节点:
            simplified = self.代码简化
            new_children.append(simplified)
        node.子节点 = new_children
        
        # 简化双重否定
        if node.类型 == ASTNodeType.一元运算:
            if node.属性.get("运算符") == "非":
                if len(node.子节点) > 0:
                    child = node.子节点[0]
                    if child.类型 == ASTNodeType.一元运算:
                        if child.属性.get("运算符") == "非":
                            self.optimization_count += 1
                            return child.子节点[0] if child.子节点 else child
        
        # 简化布尔表达式
        if node.类型 == ASTNodeType.二元运算:
            op = node.属性.get("运算符", "")
            
            if len(node.子节点) >= 2:
                left = node.子节点[0]
                right = node.子节点[1]
                
                # 简化 x == True 为 x
                if op == "==" and right.类型 == ASTNodeType.字面量 and right.值 == True:
                    self.optimization_count += 1
                    return left
                
                # 简化 x == False 为 非 x
                if op == "==" and right.类型 == ASTNodeType.字面量 and right.值 == False:
                    self.optimization_count += 1
                    return ASTNode(
                        ASTNodeType.一元运算,
                        属性={"运算符": "非"},
                        子节点=[left],
                        行号=node.行号,
                        列号=node.列号
                    )
        
        return node
    
    def 获取优化统计(self) -> Dict[str, int]:
        """获取优化统计信息
        
        Returns:
            统计信息字典
        """
        return {
            "常量折叠次数": self.optimization_count,
            "删除死代码数量": self.removed_dead_code
        }


def 优化AST(ast: ASTNode) -> ASTNode:
    """优化AST
    
    Args:
        ast: AST根节点
        
    Returns:
        优化后的AST
    """
    optimizer = ASTOptimizer()
    return optimizer.优化


if __name__ == "__main__":
    # 测试代码
    from parser import ASTNode, ASTNodeType
    
    # 创建测试AST: 1 + 2
    ast = ASTNode(ASTNodeType.程序)
    expr = ASTNode(ASTNodeType.二元运算, 属性={"运算符": "+"})
    expr.添加子节点(ASTNode(ASTNodeType.字面量, 值=1))
    expr.添加子节点(ASTNode(ASTNodeType.字面量, 值=2))
    ast.添加子节点
    
    optimizer = ASTOptimizer()
    optimized = optimizer.优化
    
    print("优化前:", ast.转字典())
    print("优化后:", optimized.转字典())
    print("优化统计:", optimizer.获取优化统计())
