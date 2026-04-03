
import flet as ft
import pyperclip
import json
import sys       # 【新增】：用来获取 exe 内部临时路径
import os
import platform  # 新增：判断操作系统的库
import ctypes    # 新增：调用 Windows 底层 API 的库

DATA_FILE = "commands_data.json"

def main(page: ft.Page):
    if platform.system() == "Windows":
        try:
            # 随便写一串独一无二的英文标识符
            my_app_id = 'my_company.my_command_box.version_4' 
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(my_app_id)
        except Exception:
            pass
    # --- 窗口基础设置 ---
    page.title = "我的命令小抄本 - 丝滑重制版"
    page.window.width = 850
    page.window.height = 700
    page.window.icon = "logo.ico"  
    page.theme_mode = ft.ThemeMode.SYSTEM 
    page.padding = 20

    def load_data():
        if not os.path.exists(DATA_FILE):
            return []
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []

    def save_data():
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(commands_list, f, ensure_ascii=False, indent=4)

    commands_list = load_data()
    categories = ["git", "conda", "docker", "python", "linux", "默认"]
    
    for cmd in commands_list:
        c = cmd.get("category", "默认")
        if c not in categories:
            categories.append(c)

    # --- 顶部：搜索区域 ---
    search_cat_dropdown = ft.Dropdown(
        options=[ft.dropdown.Option("全部")] + [ft.dropdown.Option(c) for c in categories],
        value="全部",
        width=120
    )
    # 【真正的罪魁祸首】：Flet 新版的下拉框事件叫 on_select，不叫 on_change ！！！
    search_cat_dropdown.on_select = lambda e: render_list()
    
    search_input = ft.TextField(
        hint_text="输入关键词...", 
        expand=True
    )
    # TextField 没改名，依然叫 on_change
    search_input.on_change = lambda e: render_list() 
    
    search_btn = ft.Button("搜索", on_click=lambda e: render_list())

    search_row = ft.Row([search_cat_dropdown, search_input, search_btn])

    # --- 中间：列表区域 ---
    list_view = ft.ListView(expand=True, spacing=10, auto_scroll=False)

    # --- 底部：添加区域 ---
    add_cat_input = ft.TextField(hint_text="分类 (默认)", width=120)
    add_cmd_input = ft.TextField(hint_text="输入命令 (如: git pull)", expand=True)
    add_desc_input = ft.TextField(hint_text="输入作用说明", expand=True)
    
    add_btn = ft.Button("保存 (Enter)")

    add_cat_input.on_submit = lambda e: add_cmd()
    add_cmd_input.on_submit = lambda e: add_cmd()
    add_desc_input.on_submit = lambda e: add_cmd()
    add_btn.on_click = lambda e: add_cmd()

    add_row = ft.Row([add_cat_input, add_cmd_input, add_desc_input, add_btn])

    # --- 核心逻辑 ---
    def render_list():
        list_view.controls.clear()
        filter_cat = search_cat_dropdown.value
        # 【防崩溃】：Flet 输入框清空时会变成 None，直接用 .lower() 会报错，加了保护
        keyword = search_input.value.lower() if search_input.value else ""

        found_items = []
        for item in commands_list:
            item_cat = item.get("category", "默认")
            if filter_cat != "全部" and item_cat != filter_cat:
                continue
            if keyword:
                if keyword not in item["command"].lower() and keyword not in item["desc"].lower() and keyword not in item_cat.lower():
                    continue
            found_items.append(item)

        if not found_items:
            list_view.controls.append(ft.Text("空空如也...", size=16, color=ft.Colors.GREY))
        else:
            for item in found_items:
                list_view.controls.append(create_card(item))
        
        page.update()

    def add_cmd():
        # 【防崩溃】：同理，防止空输入提交时 .strip() 报错
        cat = add_cat_input.value.strip() if add_cat_input.value else "默认"
        cmd = add_cmd_input.value.strip() if add_cmd_input.value else ""
        desc = add_desc_input.value.strip() if add_desc_input.value else ""

        if not cmd or not desc:
            return

        new_item = {"category": cat, "command": cmd, "desc": desc}
        commands_list.insert(0, new_item) 
        save_data()

        if cat not in categories:
            categories.append(cat)
            search_cat_dropdown.options.append(ft.dropdown.Option(cat))

        add_cmd_input.value = ""
        add_desc_input.value = ""
        search_input.value = ""
        search_cat_dropdown.value = "全部"
        
        render_list()

    def create_card(item):
        def copy_click(e):
            # 复制逻辑
            pyperclip.copy(item["command"])
            sb = ft.SnackBar(ft.Text(f"已复制: {item['command']}"), duration=1500)
            page.overlay.append(sb)
            sb.open = True
            page.update()

        def edit_click(e):
            edit_cat = ft.TextField(label="分类", value=item.get("category", "默认"))
            edit_cmd = ft.TextField(label="命令", value=item["command"])
            edit_desc = ft.TextField(label="说明", value=item["desc"])

            def save_edit(e=None):
                item["category"] = edit_cat.value.strip() if edit_cat.value else "默认"
                item["command"] = edit_cmd.value.strip() if edit_cmd.value else ""
                item["desc"] = edit_desc.value.strip() if edit_desc.value else ""
                save_data()
                render_list()
                dlg.open = False
                page.update()

            def close_dlg(e):
                dlg.open = False
                page.update()

            edit_cat.on_submit = save_edit
            edit_cmd.on_submit = save_edit
            edit_desc.on_submit = save_edit

            dlg = ft.AlertDialog(
                title=ft.Text("编辑命令"),
                content=ft.Column([edit_cat, edit_cmd, edit_desc], tight=True),
                actions=[
                    ft.Button("取消", on_click=close_dlg),
                    ft.Button("保存", on_click=save_edit),
                ]
            )
            page.overlay.append(dlg)
            dlg.open = True
            page.update()

        def del_click(e):
            def confirm_del(e):
                commands_list.remove(item)
                save_data()
                render_list()
                dlg.open = False
                page.update()

            def close_dlg(e):
                dlg.open = False
                page.update()

            dlg = ft.AlertDialog(
                title=ft.Text("确认删除"),
                content=ft.Text(f"确定要删除这条命令吗？\n{item['command']}"),
                actions=[
                    ft.Button("取消", on_click=close_dlg),
                    ft.Button("删除", on_click=confirm_del, color=ft.Colors.RED),
                ]
            )
            page.overlay.append(dlg)
            dlg.open = True
            page.update()

        return ft.Card(
            elevation=2,
            content=ft.Container(
                padding=15,
                content=ft.Row([
                    ft.Text(f"[{item.get('category', '默认')}]", color=ft.Colors.ORANGE, weight=ft.FontWeight.BOLD, width=70),
                    ft.Column([
                        ft.Text(item["command"], font_family="Consolas", weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_400, selectable=True),
                        ft.Text(item["desc"], color=ft.Colors.GREY_500, selectable=True)
                    ], expand=True),
                    ft.IconButton(icon=ft.Icons.COPY, on_click=copy_click, tooltip="复制"),
                    ft.IconButton(icon=ft.Icons.EDIT, icon_color=ft.Colors.ORANGE, on_click=edit_click, tooltip="编辑"),
                    ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED, on_click=del_click, tooltip="删除"),
                ])
            )
        )

    # --- 组合界面 ---
    page.add(
        search_row,
        ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
        list_view,
        ft.Divider(height=10, color=ft.Colors.TRANSPARENT),
        add_row
    )
    
    render_list()

if __name__ == "__main__":
    # 【终极魔法】：判断当前是 python 运行，还是 exe 运行
    if getattr(sys, 'frozen', False):
        # 如果是 exe 运行，去系统临时解压目录里找 assets
        assets_path = os.path.join(sys._MEIPASS, "assets")
    else:
        # 如果是 python app.py 运行，就在当前目录找
        assets_path = "assets"

    ft.run(main, assets_dir=assets_path)