# ClipGuard - 剪贴板图片监控工具

一个专为设计师、内容创作者和其他频繁处理图片的专业人士设计的轻量级剪贴板监控工具。

## 功能特性

- **自动监控**: 实时监控系统剪贴板中的图片内容
- **智能保存**: 根据自定义规则自动保存图片到指定目录
- **用户界面**: 简洁直观的PyQt5图形界面
- **配置管理**: 支持自定义存储路径和文件命名规则
- **历史记录**: 显示最近保存的图片列表
- **错误处理**: 完善的异常处理和日志记录

## 系统要求

- Windows 10/11
- Python 3.7+
- PyQt5
- Pillow (PIL)
- pywin32

## 安装

1. 克隆或下载项目文件
2. 安装依赖包：
   ```bash
   pip install -r requirements.txt
   ```

## 使用方法

1. 运行主程序：
   ```bash
   python main.py
   ```

2. 在界面中：
   - 设置存储路径（点击"浏览"按钮选择目录）
   - 设置文件命名规则（支持 {timestamp} 和 {index} 占位符）
   - 点击"开始监控"按钮启用剪贴板监控
   - 查看"最近保存的图片"列表中的历史记录

3. 双击列表中的图片项可打开对应的图片文件

## 配置说明

### 文件命名规则
支持以下占位符：
- `{timestamp}`: 保存时的日期时间戳（格式：YYYYMMDD_HHMMSS）
- `{index}`: 自动递增的索引号

示例：
- `img_{timestamp}_{index}` → `img_20231201_143022_1.png`
- `screenshot_{timestamp}` → `screenshot_20231201_143022.png`

### 存储路径
- 必须是绝对路径
- 路径必须可写
- 如果目录不存在，程序会自动创建

## 项目结构

```
ClipGuard/
├── main.py                 # 主程序入口
├── requirements.txt        # 依赖包列表
├── README.md              # 说明文档
├── models/                # 数据模型层
│   ├── config_model.py   # 配置管理
│   └── image_model.py    # 图片处理
├── views/                 # 视图层
│   └── main_view.py      # 主界面
├── controllers/           # 控制器层
│   └── main_controller.py # 主控制器
├── utils/                 # 工具模块
│   ├── exceptions.py     # 自定义异常
│   └── logger.py         # 日志记录器
└── tests/                 # 测试用例
    ├── test_config_model.py
    ├── test_image_model.py
    └── test_exceptions.py
```

## 架构设计

项目采用MVC（Model-View-Controller）设计模式：

- **Model**: 负责数据处理和业务逻辑
  - `ConfigModel`: 配置数据的持久化和验证
  - `ImageModel`: 图片的获取、保存和管理

- **View**: 负责用户界面的显示
  - `MainView`: PyQt5实现的图形界面

- **Controller**: 负责协调Model和View
  - `MainController`: 处理用户输入和事件响应

## 错误处理

程序包含完善的错误处理机制：

- **配置错误**: 配置文件损坏或权限问题
- **图片处理错误**: 图片格式错误或保存失败
- **剪贴板错误**: 剪贴板访问失败
- **验证错误**: 用户输入不符合要求

所有错误都会记录到日志文件，并显示给用户友好的提示信息。

## 日志记录

程序会自动创建 `logs/` 目录并记录运行日志：

- 日志文件位置: `logs/clipguard_YYYYMMDD.log`
- 日志级别: DEBUG（文件）、INFO（控制台）
- 日志轮转: 单个文件最大10MB，保留5个备份文件

## 测试

运行单元测试：
```bash
python -m unittest discover tests/
```

## 许可证

本项目采用 MIT 许可证。

## 贡献

欢迎提交 Issue 和 Pull Request 来改进这个项目。

## 版本历史

- v1.0.0: 初始版本，支持基本的剪贴板监控和配置管理功能