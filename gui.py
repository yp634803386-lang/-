import customtkinter as ctk
import os
import threading
import sys
import subprocess
from image_generator import ImageGenerator
from tuchong_uploader import TuchongUploader

# 设置外观
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def get_executable_dir():
    """ 获取可执行文件所在的目录 """
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.abspath(".")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("图虫 AI 供稿自动化工具 v2.0")
        self.geometry("900x700")

        # 确保目录在 EXE 同级目录下
        self.output_dir = os.path.join(get_executable_dir(), "ai_works")
        self.login_state_path = os.path.join(get_executable_dir(), "tuchong_login.json")

        # 初始化组件
        self.generator = ImageGenerator(output_dir=self.output_dir)
        self.uploader = TuchongUploader(storage_state_path=self.login_state_path)

        # 配置网格布局
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 左侧边栏
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="AI 供稿面板", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.btn_login = ctk.CTkButton(self.sidebar_frame, text="登录图虫供稿平台", command=self.handle_login, fg_color="#3498db")
        self.btn_login.grid(row=1, column=0, padx=20, pady=10)

        self.btn_open_folder = ctk.CTkButton(self.sidebar_frame, text="查看生成作品", command=self.handle_open_folder, fg_color="#7f8c8d")
        self.btn_open_folder.grid(row=2, column=0, padx=20, pady=10)

        self.btn_generate = ctk.CTkButton(self.sidebar_frame, text="仅 AI 绘图", command=self.handle_generate)
        self.btn_generate.grid(row=3, column=0, padx=20, pady=10)

        self.btn_upload = ctk.CTkButton(self.sidebar_frame, text="仅上传作品", command=self.handle_upload)
        self.btn_upload.grid(row=4, column=0, padx=20, pady=10)

        self.btn_full = ctk.CTkButton(self.sidebar_frame, text="一键 AI 生成并上传", command=self.handle_full_process, fg_color="#2ecc71", hover_color="#27ae60")
        self.btn_full.grid(row=5, column=0, padx=20, pady=10)

        # 右侧主内容区
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(1, weight=1)

        # AI 绘图设置
        self.settings_label = ctk.CTkLabel(self.main_frame, text="AI 绘图设置 (零安装 AI 引擎)", font=ctk.CTkFont(size=16, weight="bold"))
        self.settings_label.grid(row=0, column=0, columnspan=2, padx=20, pady=(10, 10), sticky="w")

        # Prompt
        ctk.CTkLabel(self.main_frame, text="描述词 (Prompt):").grid(row=1, column=0, padx=20, pady=5, sticky="e")
        self.entry_prompt = ctk.CTkEntry(self.main_frame, placeholder_text="例如: A stunning landscape of a frozen lake under aurora")
        self.entry_prompt.insert(0, "A stunning landscape of a frozen lake under aurora")
        self.entry_prompt.grid(row=1, column=1, padx=20, pady=5, sticky="ew")

        # 风格选择
        ctk.CTkLabel(self.main_frame, text="艺术风格:").grid(row=2, column=0, padx=20, pady=5, sticky="e")
        self.style_option = ctk.CTkOptionMenu(self.main_frame, values=["photography", "cinematic", "digital art", "oil painting", "watercolor"])
        self.style_option.grid(row=2, column=1, padx=20, pady=5, sticky="w")

        # 图片数量
        ctk.CTkLabel(self.main_frame, text="生成数量:").grid(row=3, column=0, padx=20, pady=5, sticky="e")
        self.num_slider = ctk.CTkSlider(self.main_frame, from_=1, to=10, number_of_steps=9)
        self.num_slider.set(2)
        self.num_slider.grid(row=3, column=1, padx=20, pady=5, sticky="ew")
        self.num_label = ctk.CTkLabel(self.main_frame, text="2")
        self.num_label.grid(row=3, column=2, padx=(0, 20), pady=5)
        self.num_slider.configure(command=lambda v: self.num_label.configure(text=str(int(v))))

        # 图片尺寸
        ctk.CTkLabel(self.main_frame, text="图片尺寸:").grid(row=4, column=0, padx=20, pady=5, sticky="e")
        self.size_option = ctk.CTkOptionMenu(self.main_frame, values=["1024x1024", "1920x1080", "1080x1920"])
        self.size_option.grid(row=4, column=1, padx=20, pady=5, sticky="w")

        # 日志输出区
        self.log_label = ctk.CTkLabel(self.main_frame, text="运行状态日志", font=ctk.CTkFont(size=16, weight="bold"))
        self.log_label.grid(row=5, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="w")
        
        self.log_textbox = ctk.CTkTextbox(self.main_frame, height=250)
        self.log_textbox.grid(row=6, column=0, columnspan=3, padx=20, pady=(0, 20), sticky="nsew")
        self.main_frame.grid_rowconfigure(6, weight=1)

    def log(self, message):
        self.log_textbox.insert("end", f"{message}\n")
        self.log_textbox.see("end")

    def run_async(self, func, *args):
        self.btn_login.configure(state="disabled")
        self.btn_generate.configure(state="disabled")
        self.btn_upload.configure(state="disabled")
        self.btn_full.configure(state="disabled")
        
        def wrapper():
            try:
                func(*args)
            except Exception as e:
                self.log(f"运行时出错: {str(e)}")
            finally:
                self.btn_login.configure(state="normal")
                self.btn_generate.configure(state="normal")
                self.btn_upload.configure(state="normal")
                self.btn_full.configure(state="normal")

        threading.Thread(target=wrapper, daemon=True).start()

    def handle_login(self):
        def task():
            self.log(">>> 正在启动 Edge 浏览器并打开图虫供稿平台...")
            self.log("提示: 请在弹出的浏览器中完成登录，程序会自动保存状态。")
            self.uploader.save_login_state(headless=False)
            self.log(">>> 登录流程已关闭。")
        self.run_async(task)

    def handle_open_folder(self):
        path = self.output_dir
        if not os.path.exists(path):
            os.makedirs(path)
        if os.name == 'nt':
            os.startfile(path)
        else:
            subprocess.run(['open', path])
        self.log(f">>> 已打开目录: {path}")

    def handle_generate(self):
        def task():
            prompt = self.entry_prompt.get()
            num = int(self.num_slider.get())
            style = self.style_option.get()
            size_str = self.size_option.get()
            w, h = map(int, size_str.split('x'))
            
            self.log(f">>> 正在通过在线 AI 引擎生成 {num} 张作品...")
            paths = self.generator.batch_generate([prompt] * num, size=(w, h), style=style)
            self.log(f">>> 已完成 {len(paths)} 张图片的生成。")
            return paths
        self.run_async(task)

    def handle_upload(self):
        def task():
            image_paths = [os.path.join(self.output_dir, f) for f in os.listdir(self.output_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]
            if not image_paths:
                self.log("错误: 没有找到可上传的作品。")
                return
            self.log(f">>> 正在上传 {len(image_paths)} 张作品到供稿平台...")
            success = self.uploader.upload_images(image_paths, headless=False)
            if success:
                self.log(">>> 上传流程模拟完成！")
            else:
                self.log(">>> 上传过程中断或失败。")
        self.run_async(task)

    def handle_full_process(self):
        def task():
            # 1. AI 绘图
            prompt = self.entry_prompt.get()
            num = int(self.num_slider.get())
            style = self.style_option.get()
            size_str = self.size_option.get()
            w, h = map(int, size_str.split('x'))
            
            self.log(">>> 步骤 1: 正在通过在线 AI 引擎生成图片...")
            image_paths = self.generator.batch_generate([prompt] * num, size=(w, h), style=style)
            
            if not image_paths:
                self.log("错误: AI 生成图片失败，停止后续流程。")
                return

            # 2. 上传
            self.log(f">>> 步骤 2: 正在上传 {len(image_paths)} 张 AI 作品...")
            success = self.uploader.upload_images(image_paths, headless=False)
            if success:
                self.log(">>> AI 供稿全流程完成！")
            else:
                self.log(">>> 流程在上传阶段遇到问题。")

        self.run_async(task)

if __name__ == "__main__":
    app = App()
    app.mainloop()
