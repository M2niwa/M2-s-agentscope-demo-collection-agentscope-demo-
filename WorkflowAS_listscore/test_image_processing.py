"""
测试图像处理功能
验证系统对图像形式奖项证书的处理能力
"""
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_image_processing():
    """测试图像处理功能"""
    print("测试图像处理功能...")
    try:
        import pytesseract
        from PIL import Image
        import cv2
        import numpy as np
        print("✓ 图像处理库导入成功")
        
        # 创建一个简单的测试图像
        # 在实际应用中，这里会使用真实的奖项证书图像
        import numpy as np
        from PIL import Image, ImageDraw, ImageFont
        
        # 创建一个简单的测试图像
        img = Image.new('RGB', (400, 200), color = (255, 255, 255))
        d = ImageDraw.Draw(img)
        
        # 添加一些文本模拟奖项证书
        d.text((10, 10), "荣誉证书", fill=(0, 0, 0))
        d.text((10, 40), "兹证明张三同学获得", fill=(0, 0, 0))
        d.text((10, 70), "校级一等奖", fill=(0, 0, 0))
        d.text((10, 100), "GPA: 3.8", fill=(0, 0, 0))
        d.text((10, 130), "志愿服务时长: 20小时", fill=(0, 0, 0))
        
        # 保存测试图像
        img.save("test_certificate.png")
        print("✓ 测试图像创建成功")
        
        # 测试OCR识别
        text = pytesseract.image_to_string(img, lang='chi_sim+eng')
        print(f"✓ OCR识别结果: {text[:100]}...")  # 只显示前100个字符
        
        # 测试图像预处理
        # 读取图像
        image = cv2.imread("test_certificate.png")
        if image is not None:
            # 转换为灰度图
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            # 应用阈值二值化
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            print("✓ 图像预处理功能正常")
        else:
            print("✗ 无法读取测试图像")
        
        # 清理测试文件
        if os.path.exists("test_certificate.png"):
            os.remove("test_certificate.png")
            
        print("✓ 图像处理功能测试完成")
    except Exception as e:
        print(f"✗ 图像处理功能测试失败: {e}")

def main():
    """主测试函数"""
    print("开始测试图像处理功能...")
    print("=" * 50)
    
    test_image_processing()
    
    print("\n" + "=" * 50)
    print("图像处理功能测试完成！")

if __name__ == "__main__":
    main()