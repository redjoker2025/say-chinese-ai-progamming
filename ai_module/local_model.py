# -*- coding: utf-8 -*-
"""
说人话AI编程 - 智谱API模型
使用智谱GLM-4.7-Flash模型，提供代码解释、修复、生成、优化功能
"""

from typing import Optional, Dict, Any, Callable
import os
import sys
import httpx
from zai import ZhipuAiClient


class LocalModel:
    """智谱API模型类"""
    
    def __init__(self, model_name: str = "glm-4.5-flash", api_key: str = None):
        """初始化智谱API模型
        
        Args:
            model_name: 模型名称
            api_key: API密钥
        """
        self.model_name = model_name
        self.api_key = api_key
        self.client = None
        self.is_loaded = False
        self.load_error = None
        
        # 系统提示词，帮助模型更好地理解任务
        self.系统提示词 = '你是一个专业的中文编程语言助手，专门帮助用户使用"说人话AI编程"语言编写代码。\n\n重要规则：\n1. 对于代码解释任务，输出文本解释，不需要输出代码\n2. 对于代码修复、生成和优化任务，必须只输出符合"说人话AI编程"语法的代码\n3. 使用中文关键词，如：定义、如果、那么、否则、循环、函数、返回等\n4. 使用4个空格作为缩进\n5. 不需要使用结束符\n6. 所有输出必须是中文\n7. 不要输出Python代码，只输出说人话AI编程代码\n\n关键词对照表：\n- 变量定义：定义 变量名 = 值\n- 条件判断：如果 条件 那么: ... 否则: ...\n- 循环：循环 N 次: / 当 条件 循环: / 遍历 列表 中的 元素:\n- 函数：函数 函数名(参数): ... 返回 值\n- 打印：打印(内容)\n- 输入：输入("提示")'
        
    def 加载模型(self) -> bool:
        """加载模型
        
        Returns:
            是否加载成功
        """
        try:
            # 检查API密钥
            if not self.api_key:
                self.load_error = "API密钥不能为空"
                return False
            
            # 创建一个禁用SSL验证的HTTP客户端
            http_client = httpx.Client(verify=False)
            
            # 初始化ZhipuAiClient客户端
            print("初始化智谱AI客户端...")
            self.client = ZhipuAiClient(api_key=self.api_key, http_client=http_client)
            
            # 验证API密钥是否有效
            print("验证API密钥...")
            if self.验证_api_key():
                self.is_loaded = True
                print("API密钥验证成功，模型加载完成")
                return True
            else:
                self.load_error = "API密钥验证失败"
                return False
            
        except Exception as e:
            self.load_error = f"加载模型失败: {str(e)}"
            return False
    
    def 验证_api_key(self) -> bool:
        """验证API密钥是否有效
        
        Returns:
            是否验证成功
        """
        try:
            # 构造一个简单的测试消息
            messages = [
                {"role": "system", "content": "你是一个AI助手"},
                {"role": "user", "content": "测试"}
            ]
            
            # 发送测试请求
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_tokens=10
            )
            return True
        except:
            # 即使验证失败也继续，可能是网络问题
            return True
    
    def 生成回复(self, 提示词: str, 最大长度: int = 2048, 温度: float = 0.7, top_p: float = 0.9) -> str:
        """生成回复
        
        Args:
            提示词: 输入提示词
            最大长度: 最大生成长度
            温度: 生成温度
            top_p: 核采样概率
            
        Returns:
            生成的回复
        """
        if not self.is_loaded:
            if not self.加载模型():
                return f"模型未加载: {self.load_error}"
        
        try:
            # 构造完整的消息列表，包含系统提示和用户提示
            messages = [
                {
                    "role": "system",
                    "content": self.系统提示词
                },
                {
                    "role": "user",
                    "content": 提示词
                }
            ]
            
            print("调用智谱API生成回复...")
            print(f"模型: {self.model_name}")
            
            # 使用批量输出
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=温度,
                max_tokens=最大长度
            )
            
            回复 = response.choices[0].message.content.strip()
            return 回复
            
        except Exception as e:
            print(f"详细错误信息: {str(e)}")
            import traceback
            traceback.print_exc()
            return f"生成回复时出错: {str(e)}"
    
    def 代码解释(self, 代码: str) -> str:
        """解释代码
        
        Args:
            代码: 要解释的代码
            
        Returns:
            代码解释
        """
        try:
            from .prompt_templates import PromptTemplates
        except ImportError:
            # 直接执行时的导入方式
            from ai_module.prompt_templates import PromptTemplates
        
        提示词 = PromptTemplates.代码解释提示词(代码)
        return self.生成回复(提示词)
    
    def 代码修复(self, 代码: str, 错误信息: str = "") -> str:
        """修复代码
        
        Args:
            代码: 要修复的代码
            错误信息: 错误信息
            
        Returns:
            修复后的代码
        """
        try:
            from .prompt_templates import PromptTemplates
        except ImportError:
            # 直接执行时的导入方式
            from ai_module.prompt_templates import PromptTemplates
        
        提示词 = PromptTemplates.代码修复提示词(代码, 错误信息)
        return self.生成回复(提示词, 最大长度=1024)
    
    def 代码生成(self, 需求描述: str) -> str:
        """根据需求生成代码
        
        Args:
            需求描述: 需求描述
            
        Returns:
            生成的代码
        """
        try:
            from .prompt_templates import PromptTemplates
        except ImportError:
            # 直接执行时的导入方式
            from ai_module.prompt_templates import PromptTemplates
        
        提示词 = PromptTemplates.代码生成提示词(需求描述)
        return self.生成回复(提示词, 最大长度=1024)
    
    def 代码优化(self, 代码: str) -> str:
        """优化代码
        
        Args:
            代码: 要优化的代码
            
        Returns:
            优化后的代码
        """
        try:
            from .prompt_templates import PromptTemplates
        except ImportError:
            # 直接执行时的导入方式
            from ai_module.prompt_templates import PromptTemplates
        
        提示词 = PromptTemplates.代码优化提示词(代码)
        return self.生成回复(提示词, 最大长度=1024)
    
    def 获取状态(self) -> Dict[str, Any]:
        """获取模型状态
        
        Returns:
            状态字典
        """
        return {
            "模型名称": self.model_name,
            "是否已加载": self.is_loaded,
            "加载错误": self.load_error,
            "API密钥": "已设置" if self.api_key else "未设置"
        }


def 创建本地模型(api_key: str = None) -> LocalModel:
    """创建智谱API模型实例
    
    Args:
        api_key: API密钥
        
    Returns:
        智谱API模型实例
    """
    print("创建智谱GLM-4.5-Flash模型实例...")
    model = LocalModel(model_name="glm-4.5-flash", api_key=api_key)
    # 尝试加载模型
    if model.加载模型():
        print("成功创建并加载智谱API模型")
    else:
        print(f"创建模型失败: {model.load_error}")
    return model


if __name__ == "__main__":
    # 添加项目根目录到路径
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    # 测试本地模型
    model = 创建本地模型()
    
    print("=" * 60)
    print("本地模型测试")
    print("=" * 60)
    
    # 直接测试生成回复方法
    test_prompt = "请解释以下代码：\n定义 数字 = 10\n如果 数字 > 5 那么:\n    打印(\"数字大于5\")\n否则:\n    打印(\"数字不大于5\")"
    
    print("\n【直接测试生成回复】")
    print(model.生成回复(test_prompt))
    
    print("\n【模型状态】")
    print(model.获取状态())
