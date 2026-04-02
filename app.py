import customtkinter as ctk
import json
import os
from tkinter import messagebox

# 设置窗口的整体风格
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

DATA_FILE = "commands_data.json"

class CommandApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 设置窗口标题和大小
        self.title("我的命令小抄本 - CRUD增强版")
        self.geometry("750x650") 
        
        try:
            self.after(200, lambda: self.iconbitmap("logo.ico")) 
        except:
            pass # 防止没有图标文件时程序崩溃
        # 加载预先存好的命令
        self.commands_list = self.load_data()

        # --- 1. 顶部：搜索区域 ---
        self.search_frame = ctk.CTkFrame(self)
        self.search_frame.pack(pady=15, padx=20, fill="x")

        self.search_entry = ctk.CTkEntry(self.search_frame, placeholder_text="输入关键词搜索...", width=400)
        self.search_entry.pack(side="left", padx=10, pady=10)
        
        self.search_btn = ctk.CTkButton(self.search_frame, text="搜索", command=self.search_commands, width=80)
        self.search_btn.pack(side="left", padx=10, pady=10)

        # --- 2. 中间：滚动列表区域 ---
        self.scroll_frame = ctk.CTkScrollableFrame(self, width=700, height=350)
        self.scroll_frame.pack(pady=5, padx=20, fill="both", expand=True)
        
        # --- 3. 底部：添加新命令区域 ---
        self.add_frame = ctk.CTkFrame(self)
        self.add_frame.pack(pady=15, padx=20, fill="x")
        
        self.cmd_entry = ctk.CTkEntry(self.add_frame, placeholder_text="输入命令 (如: git pull)", width=200)
        self.cmd_entry.pack(side="left", padx=10, pady=10)
        
        self.desc_entry = ctk.CTkEntry(self.add_frame, placeholder_text="输入作用说明", width=200)
        self.desc_entry.pack(side="left", padx=10, pady=10)
        
        self.add_btn = ctk.CTkButton(self.add_frame, text="保存新命令", command=self.add_command, width=100)
        self.add_btn.pack(side="left", padx=10, pady=10)
        
        # 启动时显示所有命令
        self.show_results(self.commands_list)

    # --- 功能逻辑 ---
    
    def load_data(self):
        if not os.path.exists(DATA_FILE):
            return []
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.commands_list, f, ensure_ascii=False, indent=4)

    def copy_to_clipboard(self, text, button_widget):
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        button_widget.configure(text="已复制 ✔", fg_color="#2FA572")
        self.after(1000, lambda: button_widget.configure(text="复制", fg_color=["#3a7ebf", "#1f538d"]))

    # 删除功能
    def delete_command(self, item):
        if messagebox.askyesno("确认删除", f"确定要删除命令: {item['command']} 吗？"):
            self.commands_list.remove(item)
            self.save_data()
            self.search_commands() # 刷新当前视图

    # 修改功能 (弹出编辑窗口)
    def open_edit_dialog(self, item):
        # 创建一个置顶的小窗口
        edit_window = ctk.CTkToplevel(self)
        edit_window.title("编辑命令")
        edit_window.geometry("400x300")
        edit_window.attributes("-topmost", True) # 确保在最前面

        ctk.CTkLabel(edit_window, text="修改命令:", font=("微软雅黑", 12)).pack(pady=(20, 5))
        edit_cmd_entry = ctk.CTkEntry(edit_window, width=300)
        edit_cmd_entry.insert(0, item['command'])
        edit_cmd_entry.pack(pady=5)

        ctk.CTkLabel(edit_window, text="修改说明:", font=("微软雅黑", 12)).pack(pady=(10, 5))
        edit_desc_entry = ctk.CTkEntry(edit_window, width=300)
        edit_desc_entry.insert(0, item['desc'])
        edit_desc_entry.pack(pady=5)

        def do_update():
            item['command'] = edit_cmd_entry.get().strip()
            item['desc'] = edit_desc_entry.get().strip()
            self.save_data()
            self.search_commands() # 刷新主界面
            edit_window.destroy()

        save_btn = ctk.CTkButton(edit_window, text="完成修改", command=do_update)
        save_btn.pack(pady=30)

    # 显示结果到屏幕上
    def show_results(self, results):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        
        if not results:
            empty_label = ctk.CTkLabel(self.scroll_frame, text="空空如也...", font=("微软雅黑", 14))
            empty_label.pack(pady=20)
            return
            
        for item in results:
            # 创建一个卡片框
            card = ctk.CTkFrame(self.scroll_frame, fg_color=("gray90", "gray16"))
            card.pack(pady=5, padx=5, fill="x")
            
            # 卡片左边：文字信息
            info_frame = ctk.CTkFrame(card, fg_color="transparent")
            info_frame.pack(side="left", pady=10, padx=15, fill="x", expand=True)
            
            cmd_label = ctk.CTkLabel(info_frame, text=item['command'], font=("Consolas", 16, "bold"), text_color=("#005FB8", "#5CE6E6"), anchor="w")
            cmd_label.pack(fill="x")
            
            desc_label = ctk.CTkLabel(info_frame, text=item['desc'], font=("微软雅黑", 12), text_color="gray", anchor="w")
            desc_label.pack(fill="x")
            
            # 卡片右边：操作按钮组
            btn_frame = ctk.CTkFrame(card, fg_color="transparent")
            btn_frame.pack(side="right", padx=10)

            # 复制按钮
            copy_btn = ctk.CTkButton(btn_frame, text="复制", width=60)
            copy_btn.configure(command=lambda c=item['command'], b=copy_btn: self.copy_to_clipboard(c, b))
            copy_btn.pack(side="left", padx=5, pady=10)

            # 修改按钮
            edit_btn = ctk.CTkButton(btn_frame, text="编辑", width=60, fg_color="#E67E22", hover_color="#D35400")
            edit_btn.configure(command=lambda i=item: self.open_edit_dialog(i))
            edit_btn.pack(side="left", padx=5, pady=10)

            # 删除按钮
            del_btn = ctk.CTkButton(btn_frame, text="删除", width=60, fg_color="#C0392B", hover_color="#A93226")
            del_btn.configure(command=lambda i=item: self.delete_command(i))
            del_btn.pack(side="left", padx=5, pady=10)

    # 搜索功能
    def search_commands(self):
        keyword = self.search_entry.get().lower()
        if keyword == "":
            self.show_results(self.commands_list)
            return
            
        found_items = [item for item in self.commands_list if keyword in item['command'].lower() or keyword in item['desc'].lower()]
        self.show_results(found_items)

    # 添加新命令
    def add_command(self):
        cmd_text = self.cmd_entry.get().strip()
        desc_text = self.desc_entry.get().strip()
        
        if cmd_text == "" or desc_text == "":
            return 
            
        new_item = {"command": cmd_text, "desc": desc_text}
        self.commands_list.append(new_item)
        self.save_data()
        
        self.cmd_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.search_entry.delete(0, "end")
        self.show_results(self.commands_list)

if __name__ == "__main__":
    app = CommandApp()
    app.mainloop()