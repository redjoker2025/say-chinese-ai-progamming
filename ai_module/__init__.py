# -*- coding: utf-8 -*-
"""
说人话AI编程 - AI智能辅助模块
提供规则引擎、本地模型、在线API等AI功能
"""

from .rule_engine import RuleEngine
from .local_model import LocalModel
from .prompt_templates import PromptTemplates

__all__ = ['RuleEngine', 'LocalModel', 'PromptTemplates']
