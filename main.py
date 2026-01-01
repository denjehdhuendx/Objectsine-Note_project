import webview
import os
import json
from webview.menu import Menu, MenuAction, MenuSeparator

# 当前文件路径
current_dir = os.path.dirname(os.path.abspath(__file__))
index_path = os.path.join(current_dir, 'index.html')

# 全局变量存储窗口实例
window = None

def save_file():
    """保存文件"""
    try:
        # 使用推荐的FileDialog.SAVE代替已弃用的SAVE_DIALOG
        # 使用用户文档目录作为默认保存位置，而不是根目录
        file_path = window.create_file_dialog(
            webview.FileDialog.SAVE,
            directory=os.path.expanduser('~/Documents'),  # 用户文档目录
            save_filename='document.html'
        )
        
        if file_path and file_path[0]:
            # 确保路径不是目录，并且有.html扩展名
            file_path_str = file_path[0]
            # 防止保存到根目录
            if file_path_str == '/':
                file_path_str = os.path.expanduser('~/Documents/document.html')
            elif os.path.isdir(file_path_str):
                # 如果是目录，使用默认文件名
                file_path_str = os.path.join(file_path_str, 'document.html')
            elif not file_path_str.endswith('.html'):
                # 如果没有.html扩展名，添加它
                file_path_str += '.html'
            
            content = window.evaluate_js('saveContent()')
            if content:
                with open(file_path_str, 'w', encoding='utf-8') as f:
                    f.write(content)
    except Exception as e:
        # 显示错误消息给用户，正确转义字符串
        error_msg = str(e).replace("'", "\\'").replace("\"", "\\\"")
        window.evaluate_js(f"alert('保存文件失败: {error_msg}')")

def open_file():
    """打开文件"""
    try:
        # 使用推荐的FileDialog.OPEN代替已弃用的OPEN_DIALOG
        # 使用用户文档目录作为默认打开位置，而不是根目录
        file_path = window.create_file_dialog(
            webview.FileDialog.OPEN,
            directory=os.path.expanduser('~/Documents'),  # 用户文档目录
            file_types=('HTML files (*.html)',)
        )
        if file_path and file_path[0]:
            file_path_str = file_path[0]
            # 防止打开根目录下的文件
            if file_path_str == '/':
                error_msg = '不能打开根目录，请选择有效的HTML文件。'
                # 转义单引号和双引号
                error_msg = error_msg.replace("'", "\\'").replace('"', '\\"')
                window.evaluate_js(f"alert('{error_msg}')")
                return
            with open(file_path_str, 'r', encoding='utf-8') as f:
                content = f.read()
            window.evaluate_js(f'loadContent({json.dumps(content)})')
    except Exception as e:
        # 显示错误消息给用户，正确转义字符串
        error_msg = str(e).replace("'", "\\'").replace("\"", "\\\"")
        window.evaluate_js(f"alert('打开文件失败: {error_msg}')")

def new_file():
    """新建文件"""
    window.evaluate_js('document.getElementById("editor").innerHTML = ""')

def exit_app():
    """退出应用"""
    window.destroy()

def undo():
    """撤销"""
    window.evaluate_js('document.execCommand("undo", false, null)')

def redo():
    """重做"""
    window.evaluate_js('document.execCommand("redo", false, null)')

def cut():
    """剪切"""
    window.evaluate_js('document.execCommand("cut", false, null)')

def copy():
    """复制"""
    window.evaluate_js('document.execCommand("copy", false, null)')

def paste():
    """粘贴"""
    window.evaluate_js('document.execCommand("paste", false, null)')

def delete():
    """删除"""
    window.evaluate_js('document.execCommand("delete", false, null)')

def format_bold():
    """粗体"""
    window.evaluate_js('document.execCommand("bold", false, null)')

def format_underline():
    """下划线"""
    window.evaluate_js('document.execCommand("underline", false, null)')

def format_strikethrough():
    """删除线"""
    window.evaluate_js('document.execCommand("strikeThrough", false, null)')

def format_heading(level):
    """设置标题级别"""
    window.evaluate_js(f'document.execCommand("formatBlock", false, "h{level}")')

def insert_code():
    """插入代码块"""
    window.evaluate_js('insertCode()')

def insert_note():
    """插入注意块"""
    window.evaluate_js('insertNote()')

def insert_ordered_list():
    """插入有序列表"""
    window.evaluate_js('document.execCommand("insertOrderedList", false, null)')

def insert_unordered_list():
    """插入无序列表"""
    window.evaluate_js('document.execCommand("insertUnorderedList", false, null)')

def show_about():
    """显示关于信息"""
    # pywebview 6.1中使用window创建对话框
    about_text = "Objectsine Note-随便记点东西呗\n版本 1.00.1 \n Copyright 2025 MR-SHUIJIAO©️"
    # 使用json.dumps正确转义字符串
    window.evaluate_js(f"alert({json.dumps(about_text)})")

def toggle_devtools():
    """打开/关闭调试菜单"""
    # 使用 evaluate_js 执行 JavaScript 代码来打开开发者工具
    window.evaluate_js("window.openDevTools()")

# 暴露函数给JavaScript
exposed_functions = {
    'saveFile': save_file,
    'openFile': open_file
}

# 导出为Markdown
def export_markdown():
    """导出当前内容为Markdown文件"""
    window.evaluate_js("exportToMarkdown()")

# 新建标签页
def new_tab():
    """新建标签页"""
    window.evaluate_js("createNewTab()")

# 创建菜单栏
def create_menu():
    # 文件菜单
    file_menu = Menu(
        '文件',
        [
            MenuAction('新建文件', new_file),
            MenuAction('新建标签页', new_tab),
            MenuSeparator(),
            MenuAction('打开', open_file),
            MenuAction('保存', save_file),
            MenuAction('导出为Markdown', export_markdown),
            MenuSeparator(),
            MenuAction('退出', exit_app)
        ]
    )
    
    # 编辑菜单
    edit_menu = Menu(
        '编辑',
        [
            MenuAction('撤销', undo),
            MenuAction('重做', redo),
            MenuSeparator(),
            MenuAction('剪切', cut),
            MenuAction('复制', copy),
            MenuAction('粘贴', paste),
            MenuAction('删除', delete)
        ]
    )
    
    # 格式菜单
    format_menu = Menu(
        '格式',
        [
            MenuAction('标题1', lambda: format_heading(1)),
            MenuAction('标题2', lambda: format_heading(2)),
            MenuAction('标题3', lambda: format_heading(3)),
            MenuAction('标题4', lambda: format_heading(4)),
            MenuSeparator(),
            MenuAction('粗体', format_bold),
            MenuAction('下划线', format_underline),
            MenuAction('删除线', format_strikethrough)
        ]
    )
    
    # 插入菜单
    insert_menu = Menu(
        '插入',
        [
            MenuAction('代码块', insert_code),
            MenuAction('注意块', insert_note),
            MenuSeparator(),
            MenuAction('有序列表', insert_ordered_list),
            MenuAction('无序列表', insert_unordered_list)
        ]
    )
    
    # 帮助菜单
    help_menu = Menu(
        '帮助',
        [
            MenuAction('打开调试菜单', toggle_devtools),
            MenuSeparator(),
            MenuAction('关于', show_about)
        ]
    )
    
    # 返回菜单列表
    return [file_menu, edit_menu, format_menu, insert_menu, help_menu]

if __name__ == '__main__':
    # 禁用macOS默认菜单
    webview.settings['SHOW_DEFAULT_MENUS'] = False
    
    # 创建菜单
    menu = create_menu()
    
    # 创建窗口
    window = webview.create_window(
        title='Objectsine Note',
        url=f'file://{index_path}',
        width=1000,
        height=700,
        min_size=(800, 600),
        menu=menu
    )
    
    # 启动应用
    webview.start(http_server=False)
