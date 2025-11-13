import unittest
import tempfile
import os
from unittest.mock import patch, MagicMock
from PIL import Image
import io
from models.image_model import ImageModel
from models.config_model import ConfigModel
from utils.exceptions import ImageProcessingError

class TestImageModel(unittest.TestCase):
    """测试ImageModel类的功能"""

    def setUp(self):
        """测试前的准备工作"""
        self.temp_dir = tempfile.mkdtemp()
        # 创建临时配置文件
        self.config_file = os.path.join(self.temp_dir, 'test_config.json')
        self.config_model = ConfigModel(self.config_file)
        self.config_model.set_save_path(self.temp_dir)
        self.image_model = ImageModel(self.config_model)

    def tearDown(self):
        """测试后的清理工作"""
        # 清理临时文件
        for file in os.listdir(self.temp_dir):
            file_path = os.path.join(self.temp_dir, file)
            if os.path.isfile(file_path):
                os.remove(file_path)
        if os.path.exists(self.config_file):
            os.remove(self.config_file)
        os.rmdir(self.temp_dir)

    def test_save_image_valid(self):
        """测试保存有效图片"""
        # 创建测试图片
        test_image = Image.new('RGB', (100, 100), color='red')
        filepath = self.image_model.save_image(test_image)

        # 检查文件是否创建
        self.assertTrue(os.path.exists(filepath))
        # 检查文件扩展名
        self.assertTrue(filepath.endswith('.png'))
        # 检查最近图片列表
        recent_images = self.image_model.get_recent_images()
        self.assertEqual(len(recent_images), 1)
        self.assertEqual(recent_images[0]['filename'], os.path.basename(filepath))

    def test_save_image_invalid_type(self):
        """测试保存无效类型的图片"""
        with self.assertRaises(ImageProcessingError):
            self.image_model.save_image("not an image")

    def test_save_image_custom_name(self):
        """测试保存图片时使用自定义名称"""
        test_image = Image.new('RGB', (50, 50), color='blue')
        custom_name = 'custom_test.png'
        filepath = self.image_model.save_image(test_image, custom_name)

        self.assertTrue(filepath.endswith(custom_name))
        self.assertTrue(os.path.exists(filepath))

    def test_save_image_empty_custom_name(self):
        """测试保存图片时使用空的自定义名称"""
        test_image = Image.new('RGB', (50, 50), color='green')
        with self.assertRaises(ImageProcessingError):
            self.image_model.save_image(test_image, '')

    @patch('models.image_model.win32clipboard')
    def test_get_clipboard_image_success(self, mock_clipboard):
        """测试成功从剪贴板获取图片"""
        # 创建测试图片
        test_image = Image.new('RGB', (100, 100), color='red')
        image_bytes = io.BytesIO()
        test_image.save(image_bytes, format='BMP')
        image_data = image_bytes.getvalue()

        # 配置mock
        mock_clipboard.IsClipboardFormatAvailable.return_value = True
        mock_clipboard.GetClipboardData.return_value = image_data
        mock_clipboard.OpenClipboard.return_value = True
        mock_clipboard.CloseClipboard.return_value = True

        result = self.image_model.get_clipboard_image()
        self.assertIsInstance(result, Image.Image)
        self.assertEqual(result.size, (100, 100))

    @patch('models.image_model.win32clipboard')
    def test_get_clipboard_image_no_image(self, mock_clipboard):
        """测试剪贴板中没有图片"""
        mock_clipboard.IsClipboardFormatAvailable.return_value = False
        mock_clipboard.OpenClipboard.return_value = True
        mock_clipboard.CloseClipboard.return_value = True

        result = self.image_model.get_clipboard_image()
        self.assertIsNone(result)

    @patch('models.image_model.win32clipboard')
    def test_get_clipboard_image_clipboard_error(self, mock_clipboard):
        """测试剪贴板访问错误"""
        from utils.exceptions import ClipboardError
        mock_clipboard.OpenClipboard.side_effect = Exception("Clipboard error")

        with self.assertRaises(ClipboardError):
            self.image_model.get_clipboard_image()

    def test_generate_filename(self):
        """测试文件名生成"""
        filename1 = self.image_model.generate_filename()
        filename2 = self.image_model.generate_filename()

        # 检查文件名格式
        self.assertIn('img_', filename1)
        self.assertIn('_', filename1)
        self.assertTrue(filename1.endswith('.png'))

        # 检查索引递增
        self.assertNotEqual(filename1, filename2)

    def test_recent_images_limit(self):
        """测试最近图片列表限制"""
        # 添加21张图片
        for i in range(21):
            test_image = Image.new('RGB', (10, 10), color='white')
            self.image_model.save_image(test_image)

        recent_images = self.image_model.get_recent_images()
        # 应该最多保留20张
        self.assertEqual(len(recent_images), 20)

    def test_start_stop_monitoring(self):
        """测试开始和停止监控"""
        # 开始监控
        self.image_model.start_monitoring()
        self.assertTrue(self.config_model.get_monitoring_status())

        # 停止监控
        self.image_model.stop_monitoring()
        self.assertFalse(self.config_model.get_monitoring_status())

    def test_clear_recent_images(self):
        """测试清空最近图片列表"""
        # 添加一些图片
        for i in range(3):
            test_image = Image.new('RGB', (10, 10), color='white')
            self.image_model.save_image(test_image)

        self.assertEqual(len(self.image_model.get_recent_images()), 3)

        # 清空列表
        self.image_model.clear_recent_images()
        self.assertEqual(len(self.image_model.get_recent_images()), 0)

if __name__ == '__main__':
    unittest.main()