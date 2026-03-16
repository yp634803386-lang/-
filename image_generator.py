import os
import random
import requests
import time
from PIL import Image
from io import BytesIO

class ImageGenerator:
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        # 免费 AI 绘图 API (Pollinations.ai)
        self.api_base_url = "https://pollinations.ai/p/"

    def generate_ai_image(self, prompt, filename, size=(1024, 1024), style="photography"):
        """
        通过在线 AI 引擎生成图片
        """
        # 构建增强型 Prompt
        full_prompt = f"{prompt}, {style}, highly detailed, 8k, professional lighting"
        
        # 对 Prompt 进行 URL 编码处理（简单处理空格）
        encoded_prompt = requests.utils.quote(full_prompt)
        
        # 构造 URL
        w, h = size
        url = f"{self.api_base_url}{encoded_prompt}?width={w}&height={h}&seed={random.randint(1, 99999)}&model=flux"
        
        print(f"正在通过 AI 引擎请求图片: {prompt}...")
        
        try:
            response = requests.get(url, timeout=60)
            if response.status_code == 200:
                img = Image.open(BytesIO(response.content))
                
                output_path = os.path.join(self.output_dir, filename)
                img.save(output_path, quality=95)
                print(f"AI 图片已生成并保存: {output_path}")
                return output_path
            else:
                print(f"AI 引擎请求失败，状态码: {response.status_code}")
                return None
        except Exception as e:
            print(f"请求 AI 引擎时出错: {e}")
            return None

    def batch_generate(self, prompts, prefix="ai_work", size=(1024, 1024), style="photography"):
        """
        批量生成 AI 图片
        """
        paths = []
        for i, prompt in enumerate(prompts):
            # 避免请求过快
            if i > 0:
                time.sleep(2)
            
            filename = f"{prefix}_{int(time.time())}_{i}.jpg"
            path = self.generate_ai_image(prompt, filename, size=size, style=style)
            if path:
                paths.append(os.path.abspath(path))
        return paths

if __name__ == "__main__":
    generator = ImageGenerator()
    # 测试生成
    generator.batch_generate(["A majestic mountain landscape at sunset", "Cyberpunk city street with neon lights"])
