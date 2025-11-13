from models.config_model import ConfigModel
from models.image_model import ImageModel
from views.main_view import MainView
from PyQt5.QtCore import QTimer, QThread, pyqtSignal
from PyQt5.QtWidgets import QApplication
import os
import subprocess
import sys
from utils.exceptions import ConfigError, ImageProcessingError, ClipboardError
from utils.logger import logger

class MainController:
    """
    主控制器类，负责协调Model和View之间的交互。
    处理用户输入和业务逻辑。
    """
    def __init__(self):
        # 初始化模型
        self.config_model = ConfigModel()
        self.image_model = ImageModel(self.config_model)

        # 初始化视图
        self.view = MainView()

        # 连接信号
        self.connect_signals()

        # 初始化UI显示
        self.update_view()

        # 设置定时器更新图片列表
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_recent_images)
        self.update_timer.start(2000)  # 每2秒更新一次

    def connect_signals(self):
        """
        连接视图和控制器的信号。
        """
        # 视图信号连接到控制器方法
        self.view.start_monitoring_signal.connect(self.start_monitoring)
        self.view.stop_monitoring_signal.connect(self.stop_monitoring)
        self.view.save_path_changed_signal.connect(self.change_save_path)
        self.view.naming_rule_changed_signal.connect(self.change_naming_rule)

    def update_view(self):
        """
        更新视图显示当前配置。
        """
        try:
            save_path = self.config_model.get_save_path()
            naming_rule = self.config_model.get_naming_rule()
            is_monitoring = self.config_model.get_monitoring_status()

            self.view.update_config_display(save_path, naming_rule, is_monitoring)
            self.view.update_status("配置已加载")
            logger.info("视图配置更新成功")
        except ConfigError as e:
            logger.error(f"配置错误: {e}")
            self.view.show_error("配置错误", str(e))
        except Exception as e:
            logger.error(f"更新视图时发生未知错误: {e}")
            self.view.show_error("加载配置失败", str(e))

    def start_monitoring(self):
        """
        开始监控剪贴板。
        """
        try:
            self.image_model.start_monitoring()
            self.view.update_status("开始监控剪贴板...")
            self.view.show_info("监控已启动", "ClipGuard正在监控剪贴板中的图片。")
            logger.info("剪贴板监控已启动")
        except ClipboardError as e:
            logger.error(f"启动监控失败，剪贴板错误: {e}")
            self.view.show_error("启动监控失败", f"无法访问剪贴板: {str(e)}")
            self.view.monitor_button.setChecked(False)
        except Exception as e:
            logger.error(f"启动监控时发生未知错误: {e}")
            self.view.show_error("启动监控失败", str(e))
            self.view.monitor_button.setChecked(False)

    def stop_monitoring(self):
        """
        停止监控剪贴板。
        """
        try:
            self.image_model.stop_monitoring()
            self.view.update_status("监控已停止")
            self.view.show_info("监控已停止", "ClipGuard已停止监控剪贴板。")
            logger.info("剪贴板监控已停止")
        except Exception as e:
            logger.error(f"停止监控时发生错误: {e}")
            self.view.show_error("停止监控失败", str(e))

    def change_save_path(self, new_path):
        """
        更改存储路径。
        """
        try:
            self.config_model.set_save_path(new_path)
            self.view.update_config_display(
                new_path,
                self.config_model.get_naming_rule(),
                self.config_model.get_monitoring_status()
            )
            self.view.update_status(f"存储路径已更改为: {new_path}")
            self.view.show_info("路径已更新", f"图片将保存到: {new_path}")
            logger.info(f"存储路径更改为: {new_path}")
        except (ConfigError, ValueError) as e:
            logger.error(f"更改存储路径失败: {e}")
            self.view.show_error("更改路径失败", str(e))
            # 恢复原来的路径显示
            self.view.save_path_edit.setText(self.config_model.get_save_path())

    def change_naming_rule(self, new_rule):
        """
        更改文件命名规则。
        """
        try:
            self.config_model.set_naming_rule(new_rule)
            self.view.update_status(f"命名规则已更改为: {new_rule}")
            logger.info(f"命名规则更改为: {new_rule}")
        except ValueError as e:
            logger.warning(f"无效的命名规则: {e}")
            self.view.show_error("无效的命名规则", str(e))
            # 恢复原来的规则
            self.view.naming_rule_edit.setText(self.config_model.get_naming_rule())
        except ConfigError as e:
            logger.error(f"更改命名规则失败: {e}")
            self.view.show_error("更改命名规则失败", str(e))

    def update_recent_images(self):
        """
        更新最近图片列表显示。
        """
        try:
            images = self.image_model.get_recent_images()
            self.view.update_images_list(images)
        except Exception as e:
            logger.error(f"更新图片列表失败: {e}")

    def on_image_selected(self, item):
        """
        处理图片列表项选择。
        """
        try:
            img_info = item.data(Qt.UserRole)
            if img_info:
                size_kb = img_info['size'] / 1024
                info_text = f"文件名: {img_info['filename']} | 大小: {size_kb:.1f} KB | 时间: {img_info['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}"
                self.view.image_info_label.setText(info_text)
        except Exception as e:
            print(f"显示图片信息失败: {e}")

    def on_image_double_clicked(self, item):
        """
        处理图片双击事件 - 打开图片。
        """
        try:
            img_info = item.data(Qt.UserRole)
            if img_info:
                filepath = img_info['filepath']
                if os.path.exists(filepath):
                    if sys.platform == "win32":
                        os.startfile(filepath)
                        logger.debug(f"使用系统默认程序打开图片: {filepath}")
                    else:
                        subprocess.run(['xdg-open', filepath])
                else:
                    logger.warning(f"图片文件不存在: {filepath}")
                    self.view.show_error("文件不存在", f"图片文件不存在: {filepath}")
        except OSError as e:
            logger.error(f"打开图片失败，系统错误: {e}")
            self.view.show_error("打开图片失败", f"无法打开文件: {str(e)}")
        except Exception as e:
            logger.error(f"打开图片时发生未知错误: {e}")
            self.view.show_error("打开图片失败", str(e))

    def run(self):
        """
        启动应用程序。
        """
        self.view.show()

        # 连接图片列表的信号
        self.view.images_list.itemSelectionChanged.connect(
            lambda: self.on_image_selected(self.view.images_list.currentItem()) if self.view.images_list.currentItem() else None
        )
        self.view.images_list.itemDoubleClicked.connect(self.on_image_double_clicked)