import os
import threading
from datetime import datetime
from PIL import Image, ImageGrab
import win32clipboard
import time
import io
from utils.exceptions import ImageProcessingError, ClipboardError
from utils.logger import logger

class ImageModel:
    """
    图片模型类，负责图片的保存和管理。
    支持从剪贴板获取图片并保存到指定路径。
    """
    def __init__(self, config_model):
        self.config_model = config_model
        self.recent_images = []  # 存储最近保存的图片信息
        self.monitor_thread = None
        self.monitoring = False
        self.save_index = {}  # 为命名规则中的index计数

    def get_clipboard_image(self):
        """
        从剪贴板获取图片。
        返回PIL Image对象或None。
        """
        try:
            win32clipboard.OpenClipboard()
            if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_DIB):
                data = win32clipboard.GetClipboardData(win32clipboard.CF_DIB)
                # 将DIB数据转换为PIL Image
                image = Image.open(io.BytesIO(data))
                win32clipboard.CloseClipboard()
                logger.debug("成功从剪贴板获取图片")
                return image
            else:
                win32clipboard.CloseClipboard()
                return None
        except win32clipboard.error as e:
            logger.warning(f"剪贴板操作失败: {e}")
            raise ClipboardError(f"无法访问剪贴板: {e}")
        except Exception as e:
            logger.error(f"获取剪贴板图片失败: {e}")
            try:
                win32clipboard.CloseClipboard()
            except:
                pass
            raise ImageProcessingError(f"获取剪贴板图片失败: {e}")

    def save_image(self, image, custom_name=None):
        """
        保存图片到配置的存储路径。
        返回保存的文件路径。
        """
        try:
            if not isinstance(image, Image.Image):
                raise ImageProcessingError("无效的图片对象")

            save_path = self.config_model.get_save_path()
            if not os.path.exists(save_path):
                os.makedirs(save_path)
                logger.info(f"创建存储目录: {save_path}")

            if custom_name:
                if not isinstance(custom_name, str) or not custom_name.strip():
                    raise ImageProcessingError("自定义文件名不能为空")
                filename = custom_name
            else:
                filename = self.generate_filename()

            filepath = os.path.join(save_path, filename)

            # 保存图片
            image.save(filepath)
            file_size = os.path.getsize(filepath)

            # 添加到最近图片列表
            self.recent_images.insert(0, {
                'filename': filename,
                'filepath': filepath,
                'timestamp': datetime.now(),
                'size': file_size
            })

            # 保持最近图片列表不超过20个
            if len(self.recent_images) > 20:
                self.recent_images = self.recent_images[:20]

            logger.info(f"图片保存成功: {filepath} ({file_size} bytes)")
            return filepath

        except ImageProcessingError:
            raise
        except OSError as e:
            logger.error(f"文件系统错误: {e}")
            raise ImageProcessingError(f"保存图片失败，文件系统错误: {e}")
        except Exception as e:
            logger.error(f"保存图片时发生未知错误: {e}")
            raise ImageProcessingError(f"保存图片失败: {e}")

    def generate_filename(self):
        """
        根据命名规则生成文件名。
        """
        rule = self.config_model.get_naming_rule()
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        index_key = rule.split('_')[0] if '_' in rule else 'img'
        if index_key not in self.save_index:
            self.save_index[index_key] = 1
        else:
            self.save_index[index_key] += 1

        filename = rule.format(timestamp=timestamp, index=self.save_index[index_key])
        return f"{filename}.png"

    def start_monitoring(self):
        """
        开始监控剪贴板。
        """
        if self.monitoring:
            return

        self.monitoring = True
        self.config_model.set_monitoring_status(True)
        self.monitor_thread = threading.Thread(target=self._monitor_clipboard)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()

    def stop_monitoring(self):
        """
        停止监控剪贴板。
        """
        self.monitoring = False
        self.config_model.set_monitoring_status(False)
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1)

    def _monitor_clipboard(self):
        """
        监控剪贴板的后台线程。
        """
        last_image_data = None
        consecutive_errors = 0
        max_consecutive_errors = 5

        logger.info("开始监控剪贴板")
        while self.monitoring:
            try:
                image = self.get_clipboard_image()
                if image:
                    # 计算图片的简单哈希来检测是否是新图片
                    current_data = image.tobytes()
                    if current_data != last_image_data:
                        try:
                            self.save_image(image)
                            last_image_data = current_data
                            consecutive_errors = 0  # 重置错误计数
                        except ImageProcessingError as e:
                            logger.error(f"保存检测到的图片失败: {e}")
                            consecutive_errors += 1
                    else:
                        consecutive_errors = 0  # 重置错误计数
                else:
                    consecutive_errors = 0  # 重置错误计数

                time.sleep(0.5)  # 检查间隔

            except ClipboardError as e:
                logger.warning(f"剪贴板访问失败: {e}")
                consecutive_errors += 1
                time.sleep(1)
            except Exception as e:
                logger.error(f"监控过程中出错: {e}")
                consecutive_errors += 1
                time.sleep(1)

            # 如果连续错误太多，增加等待时间
            if consecutive_errors >= max_consecutive_errors:
                logger.warning(f"连续 {consecutive_errors} 次错误，增加等待时间")
                time.sleep(5)
                consecutive_errors = 0

        logger.info("停止监控剪贴板")

    def get_recent_images(self):
        """
        获取最近保存的图片列表。
        """
        return self.recent_images.copy()

    def clear_recent_images(self):
        """
        清空最近图片列表。
        """
        self.recent_images.clear()