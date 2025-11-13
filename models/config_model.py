import json
import os
from datetime import datetime
from utils.exceptions import ConfigError, ValidationError
from utils.logger import logger

class ConfigModel:
    """
    配置模型类，负责管理和持久化应用配置。
    包括存储路径、文件命名规则等。
    """
    def __init__(self, config_file='config.json'):
        self.config_file = config_file
        self.default_config = {
            'save_path': os.path.join(os.path.expanduser('~'), 'ClipGuard_Images'),
            'naming_rule': 'img_{timestamp}_{index}',
            'is_monitoring': False
        }
        self.config = self.load_config()

    def load_config(self):
        """
        从配置文件加载配置。
        如果文件不存在，使用默认配置。
        """
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # 验证加载的配置
                    self._validate_config(loaded_config)
                    # 合并默认配置和加载的配置
                    self.config = {**self.default_config, **loaded_config}
                    logger.info(f"配置文件加载成功: {self.config_file}")
            else:
                self.config = self.default_config.copy()
                logger.info("使用默认配置")
            return self.config
        except json.JSONDecodeError as e:
            logger.error(f"配置文件JSON格式错误: {e}")
            raise ConfigError(f"配置文件格式错误: {e}")
        except IOError as e:
            logger.error(f"读取配置文件失败: {e}")
            raise ConfigError(f"无法读取配置文件: {e}")
        except Exception as e:
            logger.error(f"加载配置时发生未知错误: {e}")
            raise ConfigError(f"加载配置失败: {e}")

    def save_config(self):
        """
        保存当前配置到文件。
        """
        try:
            # 验证配置
            self._validate_config(self.config)
            # 创建配置目录
            config_dir = os.path.dirname(self.config_file)
            if config_dir and not os.path.exists(config_dir):
                os.makedirs(config_dir)
            # 保存配置
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            logger.info(f"配置保存成功: {self.config_file}")
        except IOError as e:
            logger.error(f"保存配置文件失败: {e}")
            raise ConfigError(f"无法保存配置文件: {e}")
        except Exception as e:
            logger.error(f"保存配置时发生未知错误: {e}")
            raise ConfigError(f"保存配置失败: {e}")

    def get_save_path(self):
        """
        获取存储路径。
        """
        return self.config.get('save_path', self.default_config['save_path'])

    def set_save_path(self, path):
        """
        设置存储路径。
        """
        try:
            if not isinstance(path, str) or not path.strip():
                raise ValidationError("存储路径不能为空。")
            if not os.path.isabs(path):
                raise ValidationError("存储路径必须是绝对路径。")
            # 验证路径是否可写
            test_path = os.path.join(path, '.test_write')
            try:
                with open(test_path, 'w') as f:
                    f.write('test')
                os.remove(test_path)
            except IOError:
                raise ValidationError(f"存储路径不可写: {path}")

            self.config['save_path'] = path
            self.save_config()
            logger.info(f"存储路径已设置为: {path}")
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"设置存储路径失败: {e}")
            raise ConfigError(f"设置存储路径失败: {e}")

    def get_naming_rule(self):
        """
        获取文件命名规则。
        """
        return self.config.get('naming_rule', self.default_config['naming_rule'])

    def set_naming_rule(self, rule):
        """
        设置文件命名规则。
        支持占位符: {timestamp}, {index}
        """
        try:
            if not isinstance(rule, str) or not rule.strip():
                raise ValidationError("命名规则不能为空。")
            if '{timestamp}' not in rule and '{index}' not in rule:
                raise ValidationError("命名规则必须包含 {timestamp} 或 {index} 占位符。")
            # 验证规则格式
            if '{' in rule and '}' in rule:
                # 检查是否有未闭合的占位符
                import re
                placeholders = re.findall(r'\{([^}]+)\}', rule)
                for placeholder in placeholders:
                    if placeholder not in ['timestamp', 'index']:
                        raise ValidationError(f"不支持的占位符: {placeholder}。只支持 {{timestamp}} 和 {{index}}。")

            self.config['naming_rule'] = rule
            self.save_config()
            logger.info(f"命名规则已设置为: {rule}")
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"设置命名规则失败: {e}")
            raise ConfigError(f"设置命名规则失败: {e}")

    def get_monitoring_status(self):
        """
        获取监控状态。
        """
        return self.config.get('is_monitoring', False)

    def set_monitoring_status(self, status):
        """
        设置监控状态。
        """
        try:
            if not isinstance(status, bool):
                raise ValidationError("监控状态必须是布尔值。")
            self.config['is_monitoring'] = status
            self.save_config()
            logger.info(f"监控状态已设置为: {'开启' if status else '关闭'}")
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"设置监控状态失败: {e}")
            raise ConfigError(f"设置监控状态失败: {e}")

    def _validate_config(self, config):
        """
        验证配置数据。
        """
        if not isinstance(config, dict):
            raise ValidationError("配置必须是字典格式。")

        # 验证必需的配置项
        required_keys = ['save_path', 'naming_rule', 'is_monitoring']
        for key in required_keys:
            if key not in config:
                raise ValidationError(f"缺少必需的配置项: {key}")

        # 验证数据类型
        if not isinstance(config.get('save_path'), str):
            raise ValidationError("save_path 必须是字符串。")
        if not isinstance(config.get('naming_rule'), str):
            raise ValidationError("naming_rule 必须是字符串。")
        if not isinstance(config.get('is_monitoring'), bool):
            raise ValidationError("is_monitoring 必须是布尔值。")