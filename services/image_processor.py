import base64
import io
from PIL import Image
from typing import List, Optional

class ImageProcessor:
    """图片处理器"""
    
    @staticmethod
    def validate_image_format(image_data: str) -> bool:
        """验证图片格式"""
        try:
            # 检查是否为有效的base64编码
            base64.b64decode(image_data, validate=True)
            return True
        except Exception:
            return False
    
    @staticmethod
    def get_image_info(image_data: str) -> Optional[dict]:
        """获取图片信息"""
        try:
            # 解码base64图片数据
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            
            return {
                "format": image.format,
                "size": image.size,
                "mode": image.mode,
                "size_bytes": len(image_bytes)
            }
        except Exception as e:
            return None
    
    @staticmethod
    def compress_image(image_data: str, max_size: int = 1024) -> str:
        """压缩图片以适应API限制"""
        try:
            # 解码base64图片数据
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            
            # 如果图片尺寸过大，进行压缩
            width, height = image.size
            if width > max_size or height > max_size:
                if width > height:
                    new_width = max_size
                    new_height = int(height * max_size / width)
                else:
                    new_height = max_size
                    new_width = int(width * max_size / height)
                
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # 转换为JPEG格式并压缩
            output_buffer = io.BytesIO()
            image.save(output_buffer, format='JPEG', quality=85)
            compressed_bytes = output_buffer.getvalue()
            
            # 重新编码为base64
            return base64.b64encode(compressed_bytes).decode('utf-8')
            
        except Exception as e:
            # 如果压缩失败，返回原始数据
            return image_data
    
    @staticmethod
    def extract_images_from_messages(messages: List[dict]) -> List[str]:
        """从消息中提取图片数据，支持旧格式(images字段)和新多模态格式(content数组)"""
        images = []
        for message in messages:
            if message.get("role") == "user":
                # 处理旧格式：images字段
                if message.get("images"):
                    images.extend(message["images"])

                # 处理新格式：content数组中的image_url
                content = message.get("content")
                if isinstance(content, list):
                    for item in content:
                        if isinstance(item, dict) and item.get('type') == 'image_url':
                            image_url = item.get('image_url', {})
                            if isinstance(image_url, dict):
                                url = image_url.get('url', '')
                                if url.startswith('data:image/'):
                                    # 提取base64数据
                                    base64_data = url.split(',', 1)[-1]
                                    images.append(base64_data)
        return images

# 全局图片处理器实例
image_processor = ImageProcessor()
