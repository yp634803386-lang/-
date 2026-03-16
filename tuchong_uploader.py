from playwright.sync_api import sync_playwright
import time
import os
import json

class TuchongUploader:
    def __init__(self, storage_state_path="tuchong_login.json"):
        self.storage_state_path = storage_state_path
        self.base_url = "https://contributor.tuchong.com/home"
        self.upload_url = "https://contributor.tuchong.com/home" # 供稿平台首页通常就有上传入口

    def _get_browser_config(self, p):
        """
        强制寻找并使用本地 Microsoft Edge 浏览器。
        """
        # Edge 在 Windows 下的常见路径
        edge_paths = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe"),
        ]

        for path in edge_paths:
            if os.path.exists(path):
                print(f"检测到本地 Edge 浏览器: {path}")
                # 使用 lambda 延迟启动，确保 playwright 环境已准备好
                return lambda **kwargs: p.chromium.launch(executable_path=path, **kwargs)
        
        # 如果没找到 Edge，最后尝试使用系统默认的启动方式（可能报错，提示用户安装）
        print("警告: 未能在预设路径找到 Edge 浏览器，尝试默认启动...")
        return p.chromium.launch

    def save_login_state(self, headless=False):
        """
        手动登录并保存状态
        """
        with sync_playwright() as p:
            # 获取合适的启动函数
            launch_func = self._get_browser_config(p)
            try:
                browser = launch_func(headless=headless)
            except Exception as e:
                print(f"启动浏览器失败: {e}")
                return

            context = browser.new_context()
            page = context.new_page()
            
            page.goto(self.base_url)
            print("请在打开的浏览器窗口中完成登录...")
            
            # 等待直到用户登录成功
            try:
                page.wait_for_selector('.nav-user, .nav-item-publish', timeout=300000)
                print("检测到登录成功，正在保存状态...")
                context.storage_state(path=self.storage_state_path)
                print(f"登录状态已保存至: {self.storage_state_path}")
            except Exception as e:
                print(f"登录超时或失败: {e}")
            
            browser.close()

    def upload_images(self, image_paths, title="我的作品", tags=["摄影", "原创"], headless=True):
        """
        使用保存的状态自动上传图片
        """
        if not os.path.exists(self.storage_state_path):
            print(f"未找到登录状态文件: {self.storage_state_path}，请先运行登录保存程序。")
            return False

        with sync_playwright() as p:
            # 获取合适的启动函数
            launch_func = self._get_browser_config(p)
            try:
                browser = launch_func(headless=headless)
            except Exception as e:
                print(f"启动浏览器失败: {e}")
                return False

            context = browser.new_context(storage_state=self.storage_state_path)
            page = context.new_page()
            
            try:
                # 1. 访问发布页面
                page.goto(self.upload_url)
                
                # 检查是否成功进入发布页（如果没登录会跳转）
                if "login" in page.url:
                    print("登录状态失效，请重新登录。")
                    return False

                print(f"正在上传 {len(image_paths)} 张图片...")
                
                # 2. 触发文件选择器并上传
                # 图虫通常有一个隐藏的 input[type="file"]
                # 或者需要点击上传按钮触发
                
                # 尝试直接设置 input[type="file"]
                # 这里的选择器需要根据图虫实际页面实时调整，目前基于常见结构
                file_input = page.query_selector('input[type="file"]')
                if file_input:
                    file_input.set_input_files(image_paths)
                else:
                    # 如果找不到 input，尝试点击触发
                    with page.expect_file_chooser() as fc_info:
                        # 假设上传区域的选择器，如 .upload-area 或包含 "上传" 的按钮
                        page.click('text=点击上传, .upload-btn') 
                    file_chooser = fc_info.value
                    file_chooser.set_files(image_paths)

                # 3. 等待上传进度条完成
                print("等待上传完成...")
                # 等待直到上传列表中的图片都准备好（通常会有预览图或状态变化）
                # 这里使用简单的等待或特定的选择器
                page.wait_for_selector('.upload-item-ready, .upload-item-success', timeout=60000)
                
                # 4. 填写标题和标签
                print("填写作品信息...")
                # 这里的选择器需要根据实际页面调整
                # 示例：
                # page.fill('input[placeholder="添加标题"]', title)
                # page.fill('textarea[placeholder="添加描述"]', f"{title} - 自动上传")
                
                # 标签输入通常比较复杂（可能有下拉提示）
                # for tag in tags:
                #     page.fill('.tag-input', tag)
                #     page.keyboard.press("Enter")

                # 5. 点击发布
                # page.click('button:has-text("发布"), .publish-btn')
                
                # 为了安全，这里默认不执行最后的“点击发布”，由用户确认
                print("上传并信息填写流程模拟完成（发布按钮需根据实际环境启用）。")
                
                # 停留一会儿观察
                time.sleep(5)
                
                return True
            except Exception as e:
                print(f"上传过程中出错: {e}")
                return False
            finally:
                browser.close()

if __name__ == "__main__":
    uploader = TuchongUploader()
    # 第一次使用时取消下面注释
    # uploader.save_login_state(headless=False)
    
    # 示例上传
    # uploader.upload_images(["path/to/image1.jpg"], title="测试发布")
