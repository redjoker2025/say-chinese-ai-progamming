# -*- coding: utf-8 -*-
"""
说人话AI编程 - 主入口
启动应用程序
"""

import sys
import os

# 添加项目根目录到路径
项目根目录 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 项目根目录)

# 确保图标目录存在
图标目录 = os.path.join(项目根目录, "icons")
if not os.path.exists(图标目录):
    os.makedirs(图标目录)

def main():
    """主函数"""
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QFont
    from gui.main_window import MainWindow
    
    # 创建应用
    app = QApplication(sys.argv)
    
    # 设置应用信息
    app.setApplicationName("说人话AI编程")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("说人话AI编程团队")
    
    # 设置应用图标
    from PyQt6.QtGui import QIcon
    try:
        # 尝试使用用户提供的图标
        icon_path = os.path.join(图标目录, "app_icon.ico")
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))
        else:
            # 使用默认图标
            from PyQt6.QtWidgets import QStyle
            style = app.style()
            default_icon = style.standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
            app.setWindowIcon(default_icon)
    except Exception as e:
        print(f"设置图标失败: {e}")
    
    # 设置字体
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)
    
    # 创建主窗口
    window = MainWindow()
    window.show()
    
    # 运行应用
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
