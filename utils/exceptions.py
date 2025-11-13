"""
自定义异常类，用于ClipGuard应用程序。
"""

class ClipGuardError(Exception):
    """ClipGuard基础异常类"""
    pass

class ConfigError(ClipGuardError):
    """配置相关异常"""
    pass

class ImageProcessingError(ClipGuardError):
    """图片处理相关异常"""
    pass

class ClipboardError(ClipGuardError):
    """剪贴板操作相关异常"""
    pass

class ValidationError(ClipGuardError):
    """数据验证相关异常"""
    pass