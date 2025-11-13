import unittest
from utils.exceptions import ClipGuardError, ConfigError, ImageProcessingError, ClipboardError, ValidationError

class TestExceptions(unittest.TestCase):
    """测试自定义异常类"""

    def test_clipguard_error_base(self):
        """测试基础异常类"""
        error = ClipGuardError("Test error")
        self.assertEqual(str(error), "Test error")
        self.assertIsInstance(error, Exception)

    def test_config_error(self):
        """测试配置错误"""
        error = ConfigError("Config load failed")
        self.assertEqual(str(error), "Config load failed")
        self.assertIsInstance(error, ClipGuardError)

    def test_image_processing_error(self):
        """测试图片处理错误"""
        error = ImageProcessingError("Image processing failed")
        self.assertEqual(str(error), "Image processing failed")
        self.assertIsInstance(error, ClipGuardError)

    def test_clipboard_error(self):
        """测试剪贴板错误"""
        error = ClipboardError("Clipboard access failed")
        self.assertEqual(str(error), "Clipboard access failed")
        self.assertIsInstance(error, ClipGuardError)

    def test_validation_error(self):
        """测试验证错误"""
        error = ValidationError("Validation failed")
        self.assertEqual(str(error), "Validation failed")
        self.assertIsInstance(error, ClipGuardError)

    def test_exception_inheritance(self):
        """测试异常继承关系"""
        config_error = ConfigError("test")
        image_error = ImageProcessingError("test")
        clipboard_error = ClipboardError("test")
        validation_error = ValidationError("test")

        # 所有异常都应该是ClipGuardError的子类
        self.assertIsInstance(config_error, ClipGuardError)
        self.assertIsInstance(image_error, ClipGuardError)
        self.assertIsInstance(clipboard_error, ClipGuardError)
        self.assertIsInstance(validation_error, ClipGuardError)

        # 所有异常都是Exception的子类
        self.assertIsInstance(config_error, Exception)
        self.assertIsInstance(image_error, Exception)
        self.assertIsInstance(clipboard_error, Exception)
        self.assertIsInstance(validation_error, Exception)

if __name__ == '__main__':
    unittest.main()