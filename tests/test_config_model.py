import unittest
import tempfile
import os
import json
from models.config_model import ConfigModel
from utils.exceptions import ConfigError, ValidationError

class TestConfigModel(unittest.TestCase):
    """测试ConfigModel类的功能"""

    def setUp(self):
        """测试前的准备工作"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = os.path.join(self.temp_dir, 'test_config.json')

    def tearDown(self):
        """测试后的清理工作"""
        if os.path.exists(self.config_file):
            os.remove(self.config_file)
        os.rmdir(self.temp_dir)

    def test_default_config(self):
        """测试默认配置"""
        config_model = ConfigModel(self.config_file)
        self.assertEqual(config_model.get_save_path(), os.path.join(os.path.expanduser('~'), 'ClipGuard_Images'))
        self.assertEqual(config_model.get_naming_rule(), 'img_{timestamp}_{index}')
        self.assertFalse(config_model.get_monitoring_status())

    def test_load_config_file_not_exists(self):
        """测试加载不存在的配置文件"""
        config_model = ConfigModel(self.config_file)
        # 应该使用默认配置
        self.assertTrue(os.path.exists(self.config_file))  # 配置文件应该被创建

    def test_save_and_load_config(self):
        """测试保存和加载配置"""
        config_model = ConfigModel(self.config_file)

        # 修改配置
        test_path = '/test/path'
        config_model.config['save_path'] = test_path
        config_model.save_config()

        # 创建新实例加载配置
        new_config_model = ConfigModel(self.config_file)
        self.assertEqual(new_config_model.get_save_path(), test_path)

    def test_set_save_path_valid(self):
        """测试设置有效的存储路径"""
        config_model = ConfigModel(self.config_file)
        test_path = os.path.join(self.temp_dir, 'images')
        config_model.set_save_path(test_path)
        self.assertEqual(config_model.get_save_path(), test_path)

    def test_set_save_path_invalid_empty(self):
        """测试设置空的存储路径"""
        config_model = ConfigModel(self.config_file)
        with self.assertRaises(ValidationError):
            config_model.set_save_path('')

    def test_set_save_path_invalid_relative(self):
        """测试设置相对路径"""
        config_model = ConfigModel(self.config_file)
        with self.assertRaises(ValidationError):
            config_model.set_save_path('relative/path')

    def test_set_save_path_invalid_not_writable(self):
        """测试设置不可写的路径"""
        config_model = ConfigModel(self.config_file)
        invalid_path = '/root/invalid/path'  # 假设这个路径不可写
        with self.assertRaises(ValidationError):
            config_model.set_save_path(invalid_path)

    def test_set_naming_rule_valid(self):
        """测试设置有效的命名规则"""
        config_model = ConfigModel(self.config_file)
        valid_rules = [
            'img_{timestamp}_{index}',
            'screenshot_{timestamp}',
            'clip_{index}',
            'custom_name_{timestamp}_{index}'
        ]
        for rule in valid_rules:
            with self.subTest(rule=rule):
                config_model.set_naming_rule(rule)
                self.assertEqual(config_model.get_naming_rule(), rule)

    def test_set_naming_rule_invalid_empty(self):
        """测试设置空的命名规则"""
        config_model = ConfigModel(self.config_file)
        with self.assertRaises(ValidationError):
            config_model.set_naming_rule('')

    def test_set_naming_rule_invalid_no_placeholder(self):
        """测试设置没有占位符的命名规则"""
        config_model = ConfigModel(self.config_file)
        with self.assertRaises(ValidationError):
            config_model.set_naming_rule('fixed_name')

    def test_set_naming_rule_invalid_unsupported_placeholder(self):
        """测试设置包含不支持占位符的命名规则"""
        config_model = ConfigModel(self.config_file)
        with self.assertRaises(ValidationError):
            config_model.set_naming_rule('img_{timestamp}_{invalid}')

    def test_set_monitoring_status_valid(self):
        """测试设置有效的监控状态"""
        config_model = ConfigModel(self.config_file)
        config_model.set_monitoring_status(True)
        self.assertTrue(config_model.get_monitoring_status())
        config_model.set_monitoring_status(False)
        self.assertFalse(config_model.get_monitoring_status())

    def test_set_monitoring_status_invalid_type(self):
        """测试设置无效类型的监控状态"""
        config_model = ConfigModel(self.config_file)
        with self.assertRaises(ValidationError):
            config_model.set_monitoring_status("true")

    def test_corrupted_config_file(self):
        """测试损坏的配置文件"""
        # 创建损坏的配置文件
        with open(self.config_file, 'w') as f:
            f.write('invalid json content')

        with self.assertRaises(ConfigError):
            ConfigModel(self.config_file)

if __name__ == '__main__':
    unittest.main()