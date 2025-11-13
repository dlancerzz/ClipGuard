#!/usr/bin/env python3
"""
ClipGuard - 剪贴板图片监控工具
主应用程序入口文件

功能：
- 监控系统剪贴板中的图片
- 自动保存图片到指定目录
- 提供用户界面进行配置管理

作者: AI Assistant
版本: 1.0.0
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from controllers.main_controller import MainController

def main():
    """
    应用程序主入口函数。
    """
    try:
        # 设置高DPI支持
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

        # 创建应用程序实例
        app = QApplication(sys.argv)
        app.setApplicationName("ClipGuard")
        app.setApplicationVersion("1.0.0")
        app.setOrganizationName("ClipGuard Team")

        # 创建控制器（这会初始化整个MVC结构）
        controller = MainController()

        # 运行应用程序
        controller.run()

        # 进入事件循环
        sys.exit(app.exec_())

    except ImportError as e:
        print(f"导入错误: {e}")
        print("请确保已安装所需的依赖包：")
        print("- PyQt5")
        print("- Pillow (PIL)")
        print("- pywin32")
        print("\n安装命令: pip install PyQt5 Pillow pywin32")
        sys.exit(1)

    except Exception as e:
        print(f"程序启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()