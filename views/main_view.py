from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QListWidget, QListWidgetItem,
    QFileDialog, QMessageBox, QGroupBox, QTextEdit, QSplitter
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIcon

class MainView(QMainWindow):
    """
    主视图类，负责显示用户界面。
    使用PyQt5创建响应式布局。
    """
    # 定义信号
    start_monitoring_signal = pyqtSignal()
    stop_monitoring_signal = pyqtSignal()
    save_path_changed_signal = pyqtSignal(str)
    naming_rule_changed_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.init_ui()
        self.setup_connections()

    def init_ui(self):
        """
        初始化用户界面。
        """
        self.setWindowTitle("ClipGuard - 剪贴板图片监控工具")
        self.setGeometry(100, 100, 800, 600)
        self.setMinimumSize(600, 400)

        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QVBoxLayout(central_widget)

        # 创建分割器
        splitter = QSplitter(Qt.Vertical)
        main_layout.addWidget(splitter)

        # 上半部分：配置区域
        config_widget = self.create_config_widget()
        splitter.addWidget(config_widget)

        # 下半部分：图片列表区域
        images_widget = self.create_images_widget()
        splitter.addWidget(images_widget)

        # 设置分割器比例
        splitter.setSizes([300, 300])

        # 创建状态栏
        self.status_bar = self.statusBar()
        self.status_label = QLabel("就绪")
        self.status_bar.addWidget(self.status_label)

    def create_config_widget(self):
        """
        创建配置区域的UI组件。
        """
        config_group = QGroupBox("配置设置")
        layout = QVBoxLayout(config_group)

        # 存储路径设置
        path_layout = QHBoxLayout()
        path_layout.addWidget(QLabel("存储路径:"))

        self.save_path_edit = QLineEdit()
        self.save_path_edit.setReadOnly(True)
        path_layout.addWidget(self.save_path_edit)

        self.browse_button = QPushButton("浏览...")
        self.browse_button.clicked.connect(self.browse_save_path)
        path_layout.addWidget(self.browse_button)

        layout.addLayout(path_layout)

        # 命名规则设置
        naming_layout = QHBoxLayout()
        naming_layout.addWidget(QLabel("命名规则:"))

        self.naming_rule_edit = QLineEdit()
        self.naming_rule_edit.textChanged.connect(self.on_naming_rule_changed)
        naming_layout.addWidget(self.naming_rule_edit)

        # 添加命名规则说明
        naming_help = QLabel("(使用 {timestamp} 和 {index} 占位符)")
        naming_help.setStyleSheet("color: gray; font-size: 10px;")
        naming_layout.addWidget(naming_help)

        layout.addLayout(naming_layout)

        # 监控控制
        control_layout = QHBoxLayout()

        self.monitor_button = QPushButton("开始监控")
        self.monitor_button.setCheckable(True)
        self.monitor_button.clicked.connect(self.on_monitor_button_clicked)
        control_layout.addWidget(self.monitor_button)

        self.refresh_button = QPushButton("刷新列表")
        self.refresh_button.clicked.connect(self.refresh_images)
        control_layout.addWidget(self.refresh_button)

        layout.addLayout(control_layout)

        return config_group

    def create_images_widget(self):
        """
        创建图片列表区域的UI组件。
        """
        images_group = QGroupBox("最近保存的图片")
        layout = QVBoxLayout(images_group)

        # 图片列表
        self.images_list = QListWidget()
        self.images_list.itemDoubleClicked.connect(self.on_image_double_clicked)
        layout.addWidget(self.images_list)

        # 图片信息显示
        info_layout = QHBoxLayout()

        self.image_info_label = QLabel("选择图片查看详细信息")
        info_layout.addWidget(self.image_info_label)

        self.open_folder_button = QPushButton("打开文件夹")
        self.open_folder_button.clicked.connect(self.open_save_folder)
        info_layout.addWidget(self.open_folder_button)

        layout.addLayout(info_layout)

        return images_group

    def setup_connections(self):
        """
        设置UI组件的信号连接。
        """
        # 定时器用于更新UI
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_ui)
        self.update_timer.start(1000)  # 每秒更新一次

    def browse_save_path(self):
        """
        弹出文件夹选择对话框。
        """
        path = QFileDialog.getExistingDirectory(self, "选择存储路径", self.save_path_edit.text())
        if path:
            self.save_path_changed_signal.emit(path)

    def on_monitor_button_clicked(self):
        """
        监控按钮点击事件。
        """
        if self.monitor_button.isChecked():
            self.start_monitoring_signal.emit()
            self.monitor_button.setText("停止监控")
        else:
            self.stop_monitoring_signal.emit()
            self.monitor_button.setText("开始监控")

    def on_naming_rule_changed(self):
        """
        命名规则改变事件。
        """
        rule = self.naming_rule_edit.text().strip()
        if rule:
            self.naming_rule_changed_signal.emit(rule)

    def refresh_images(self):
        """
        刷新图片列表。
        """
        # 此方法将在Controller中实现
        pass

    def on_image_double_clicked(self, item):
        """
        图片列表项双击事件。
        """
        # 此方法将在Controller中实现
        pass

    def open_save_folder(self):
        """
        打开存储文件夹。
        """
        import os
        import subprocess
        path = self.save_path_edit.text()
        if os.path.exists(path):
            subprocess.run(['explorer', path])

    def update_config_display(self, save_path, naming_rule, is_monitoring):
        """
        更新配置显示。
        """
        self.save_path_edit.setText(save_path)
        self.naming_rule_edit.setText(naming_rule)
        self.monitor_button.setChecked(is_monitoring)
        self.monitor_button.setText("停止监控" if is_monitoring else "开始监控")

    def update_images_list(self, images):
        """
        更新图片列表显示。
        """
        self.images_list.clear()
        for img_info in images:
            item_text = f"{img_info['filename']} - {img_info['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}"
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, img_info)
            self.images_list.addItem(item)

    def update_status(self, message):
        """
        更新状态栏。
        """
        self.status_label.setText(message)

    def show_error(self, title, message):
        """
        显示错误对话框。
        """
        QMessageBox.critical(self, title, message)

    def show_info(self, title, message):
        """
        显示信息对话框。
        """
        QMessageBox.information(self, title, message)

    def update_ui(self):
        """
        定期更新UI的方法。
        """
        # 此方法将在Controller中连接到实际的更新逻辑
        pass