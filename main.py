import argparse
import os
from image_generator import ImageGenerator
from tuchong_uploader import TuchongUploader

def main():
    parser = argparse.ArgumentParser(description="图虫网自动做图并上传工具")
    parser.add_argument("--login", action="store_true", help="运行手动登录并保存状态")
    parser.add_argument("--generate", action="store_true", help="仅生成图片，不上传")
    parser.add_argument("--upload", action="store_true", help="上传已生成的图片")
    parser.add_argument("--full", action="store_true", help="完整流程：生成图片并上传")
    parser.add_argument("--num", type=int, default=3, help="生成/上传图片的数量")
    
    args = parser.parse_args()

    # 初始化组件
    generator = ImageGenerator(output_dir="my_works")
    uploader = TuchongUploader(storage_state_path="tuchong_login.json")

    # 1. 处理登录
    if args.login:
        print(">>> 正在启动手动登录流程...")
        uploader.save_login_state(headless=False)
        return

    # 2. 检查登录状态（如果是上传或完整流程）
    if (args.upload or args.full) and not os.path.exists("tuchong_login.json"):
        print("错误: 未检测到登录状态 (tuchong_login.json)。")
        print("请先运行: python main.py --login")
        return

    # 3. 处理生成图片
    image_paths = []
    if args.generate or args.full:
        print(f">>> 正在生成 {args.num} 张图片...")
        texts = [f"摄影作品 {i+1} - {os.getlogin()}" for i in range(args.num)]
        image_paths = generator.batch_generate(texts, prefix="auto_work")
        print(f"已生成 {len(image_paths)} 张图片。")

    # 4. 处理上传
    if args.upload or args.full:
        # 如果是 upload 模式且没有 generate 产生的路径，则尝试寻找 output 目录下的文件
        if not image_paths:
            output_dir = "my_works"
            if os.path.exists(output_dir):
                image_paths = [os.path.abspath(os.path.join(output_dir, f)) for f in os.listdir(output_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]
                # 只取前 args.num 张
                image_paths = image_paths[:args.num]
            
        if not image_paths:
            print("错误: 没有找到可上传的图片路径。")
            return

        print(f">>> 正在上传 {len(image_paths)} 张图片到图虫...")
        success = uploader.upload_images(image_paths, title="我的自动化作品", headless=False)
        if success:
            print(">>> 流程结束，上传成功 (发布按钮可能需要手动确认)！")
        else:
            print(">>> 流程结束，上传过程中可能遇到问题。")

if __name__ == "__main__":
    main()
