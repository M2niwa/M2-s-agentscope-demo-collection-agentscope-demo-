"""
演示脚本 / Demo Script
展示系统如何处理图像形式的奖项证书 / Show how the system processes image-based award certificates
"""
import sys
import os
from PIL import Image, ImageDraw
import pytesseract
import cv2
import numpy as np

# 添加项目根目录到Python路径 / Add project root directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def create_simple_test_image():
    """创建一个简单的测试图像 / Create a simple test image"""
    print("创建简单测试图像... / Creating simple test image...")
    
    # 创建一个简单的测试图像 / Create a simple test image
    img = Image.new('RGB', (400, 200), color=(255, 255, 255))
    d = ImageDraw.Draw(img)
    
    # 添加简单的文本 / Add simple text
    d.text((50, 30), "测试图像", fill=(0, 0, 0))
    d.text((50, 70), "一等奖学金", fill=(0, 0, 0))
    d.text((50, 110), "GPA: 3.8", fill=(0, 0, 0))
    d.text((50, 150), "志愿服务: 25小时", fill=(0, 0, 0))
    
    # 保存图像 / Save image
    img.save("simple_test.png")
    print("简单测试图像已保存为 simple_test.png / Simple test image saved as simple_test.png")
    return "simple_test.png"

def test_ocr_with_simple_image():
    """使用简单图像测试OCR功能 / Test OCR functionality with simple image"""
    print("使用简单图像测试OCR功能... / Testing OCR functionality with simple image...")
    
    # 创建测试图像 / Create test image
    image_path = create_simple_test_image()
    
    try:
        # 读取图像 / Read image
        image = Image.open(image_path)
        
        # 使用不同的配置进行OCR / Use different configurations for OCR
        print("使用默认配置进行OCR... / Using default configuration for OCR...")
        text1 = pytesseract.image_to_string(image, lang='chi_sim+eng')
        print(f"默认配置结果: {repr(text1)} / Default configuration result: {repr(text1)}")
        
        # 使用PSM 6配置 / Use PSM 6 configuration
        print("使用PSM 6配置进行OCR... / Using PSM 6 configuration for OCR...")
        text2 = pytesseract.image_to_string(image, lang='chi_sim+eng', config='--psm 6')
        print(f"PSM 6配置结果: {repr(text2)} / PSM 6 configuration result: {repr(text2)}")
        
        # 转换为灰度图再测试 / Convert to grayscale and test
        print("转换为灰度图后进行OCR... / Performing OCR after converting to grayscale...")
        gray_image = image.convert('L')
        text3 = pytesseract.image_to_string(gray_image, lang='chi_sim+eng')
        print(f"灰度图结果: {repr(text3)} / Grayscale result: {repr(text3)}")
        
        # 选择最好的结果 / Select the best result
        texts = [text1, text2, text3]
        best_text = max(texts, key=len)
        print(f"\n最佳OCR结果: / Best OCR result:")
        print("-" * 30)
        print(best_text)
        print("-" * 30)
        
        # 清理测试文件 / Clean up test files
        if os.path.exists(image_path):
            os.remove(image_path)
            print(f"已清理测试文件: {image_path} / Cleaned up test file: {image_path}")
            
    except Exception as e:
        print(f"测试OCR功能时出错: {e} / Error testing OCR functionality: {e}")

def main():
    """主函数 / Main function"""
    print("=== OCR功能测试演示 === / === OCR Functionality Test Demo ===\n")
    
    # 测试OCR功能 / Test OCR functionality
    test_ocr_with_simple_image()
    
    print("\nOCR功能测试完成！ / OCR functionality test completed!")

if __name__ == "__main__":
    main()