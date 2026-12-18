import tkinter as tk
from tkinter import scrolledtext,filedialog
import darkdetect,os,subprocess,webbrowser,getpass,sys
from urllib.parse import quote
from pyairtable import Api
from datetime import datetime
cli_open_path = None

if len(sys.argv) > 1:
    cli_open_path = sys.argv[1]
class Dialog():
    def __init__(self,root,text):
        self.root=root
        self.text=text
        self.bg = root.menu_bg
        self.fg = root.menu_fg
        self.activebg = root.menu_active_bg
        self.activefg = root.menu_active_fg
    def showinfo(self):
        root_dialog=tk.Toplevel(self.root)
        root_dialog.title('信息')
        root_dialog.config(bg=self.bg)
        tk.Label(root_dialog,text=self.text,bg=self.bg,fg=self.fg).pack()
        tk.Button(root_dialog,text='确认',bg=self.bg,fg=self.fg,relief='flat',activebackground=self.activebg,activeforeground=self.activefg,command=root_dialog.destroy).pack(pady=2)
        print(1)
    def showwarning(self):
        root_dialog=tk.Toplevel(self.root)
        root_dialog.title('警告')
        root_dialog.config(bg=self.bg)
        tk.Label(root_dialog,bg=self.bg,fg=self.fg,text=self.text).pack()
        tk.Button(root_dialog,text='确认',bg=self.bg,fg=self.fg,relief='flat',activebackground=self.activebg,activeforeground=self.activefg,command=root_dialog.destroy).pack(pady=2)
    def showerror(self):
        root_dialog=tk.Toplevel(self.root)
        root_dialog.title('错误')
        root_dialog.config(bg=self.bg)
        tk.Label(root_dialog,text=self.text,bg=self.bg,fg=self.fg).pack()
        tk.Button(root_dialog,text='确认',relief='flat',bg=self.bg,fg=self.fg,activebackground=self.activebg,activeforeground=self.activefg,command=root_dialog.destroy).pack(pady=2)

def creat_label(parent,text,command):
    for t,c in zip(text,command):
        parent.add_command(label=t,command=c)

def add_label(parent,text,com):
    for t,m in zip(text,com):
        parent.add_cascade(label=t,menu=m)

def main():
    root=tk.Tk()
    root.title("*无标题 记事本")
    root.geometry('1000x600')
    root.file_save_path=None
    auto_wrap_var = tk.BooleanVar(value=True)
    root.auto_wrap_var=auto_wrap_var
    mode=darkdetect.theme()
    if mode=='Dark':
        root.config(bg='#202020')
        root.menu_bg = "#282828"
        root.menu_fg = "#E5E5E5"
        root.menu_active_bg = "#3A3A3A"
        root.menu_active_fg = "#FFFFFF"
        text_color='#222222'
    else:
        root.config(bg='#ffffff')
        root.menu_bg = "#f0f0f0"
        root.menu_fg = "#111111"
        root.menu_active_bg = "#d8d8d8"
        root.menu_active_fg = "#000000"
        text_color='#1e1e1e'

    root.r_menu = tk.Menu(root, tearoff=False,relief='sunken',bg=root.menu_bg,bd=0,fg=root.menu_fg,activebackground=root.menu_active_bg,activeforeground=root.menu_active_fg)
    root.text=scrolledtext.ScrolledText(root,undo=True,bg=text_color,font=('Segou UI',12),fg=root.menu_fg,bd=0,insertbackground=root.menu_active_fg,highlightthickness=0)
    root.text.pack(fill='both',expand=True)
    root.text.vbar.config(bg=root.menu_bg,troughcolor=root.menu_active_bg,activebackground="#555555",relief='flat')
    if cli_open_path is not None:
        try:
            with open(cli_open_path, "r", encoding="utf-8") as f:
                content = f.read()
            root.text.delete("1.0", tk.END)
            root.text.insert("1.0", content)
            root.file_save_path = cli_open_path
            root.title(os.path.basename(cli_open_path))
        except Exception as e:
            Dialog(root, text=f"打开文件失败：{e}").showerror()

    def undo():
        root.text.event_generate("<<Undo>>")
    def copy():
        root.text.event_generate("<<Copy>>")
    def paste():
        root.text.event_generate("<<Paste>>")
    def cut():
        root.text.event_generate("<<Cut>>")
    def select_all():
        root.text.tag_add("sel","1.0","end")
    def clear():
        root.text.event_generate("<<Clear>>")
    def check_wrap():
        if root.auto_wrap_var.get():
            root.text.config(wrap="word")
        else:
            root.text.config(wrap="none")
    def new_file(event=None):
        root.text.delete("1.0", "end")
        root.file_save_path = None
        root.title("*无标题 记事本")
    def go_to_line(event=None):
        s = tk.simpledialog.askstring("转到", "输入行号：")
        if not s:
            return
        try:
            line = int(s)
        except ValueError:
            Dialog(root, text="行号必须是数字").showwarning()
            return
        if line < 1:
            Dialog(root, text="行号不能小于 1").showwarning()
            return
        pos = f"{line}.0"
        root.text.see(pos)
        root.text.mark_set(tk.INSERT, pos)

    def printer():
        if root.text.get('1.0','end-1c')=='':
            Dialog(root,text='警告：请先写内容！').showwarning()
            return
        try:
            subprocess.run(["lpr"],input=root.text.get('1.0','end-1c').encode('utf-8'),check=True)
        except subprocess.CalledProcessError as e:
            Dialog(root,text=f"打印失败：{e}").showerror()
    def show_menu(event):
        root.r_menu.tk_popup(event.x_root,event.y_root)
    def web():
        try:
            sel_text=root.text.get(tk.SEL_FIRST,tk.SEL_LAST).strip()
        except:
            return
        q = quote(sel_text)
        url = f"https://www.bing.com/search?q={q}"
        webbrowser.open_new_tab(url)
    def new_window(event=None):
        main()
    def save(event=None):
        if root.file_save_path!=None:
            with open(root.file_save_path,'w',encoding='utf-8') as f:
                f.write(root.text.get('1.0','end-1c'))
            root.title(os.path.basename(root.file_save_path))
            return
        path=filedialog.asksaveasfilename(title='保存文件',defaultextension=".txt",filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")])
        if path:
            with open(path,'w',encoding='utf-8') as f:
                f.write(root.text.get('1.0','end-1c'))
                root.file_save_path=path
                root.title(os.path.basename(root.file_save_path))
    def open_file(event=None):
        try:
            p = filedialog.askopenfilename(title="打开文件",filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")])
            if not p:
                return
            with open(p, "r", encoding="utf-8") as f:
                content = f.read()
            root.text.delete("1.0", "end-1c")
            root.text.insert("1.0", content)
            root.file_save_path = p
            root.title(os.path.basename(p))
        except tk.TclError:
            return
        except Exception as e:
            Dialog(root,text=f'错误：{e}').showerror()
    def save_as(event=None):
        content = root.text.get("1.0", "end-1c")
        p = filedialog.asksaveasfilename(title="另存为",defaultextension=".txt",filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")])
        if p:
            with open(p, "w", encoding="utf-8") as f:
                f.write(content)
            root.file_save_path = p
            root.title(os.path.basename(p))
    def feedback():
        root_feed_back=tk.Toplevel(root)
        root_feed_back.title('反馈')
        root_feed_back.config(bg=root.menu_bg)
        root.feedback=scrolledtext.ScrolledText(root_feed_back,highlightthickness=0,bd=0,relief='flat',insertbackground=root.menu_fg,bg=root.menu_bg,fg=root.menu_fg)
        root.feedback.pack()
        tk.Button(root_feed_back,relief='flat',activebackground='#0088c9',text='提交反馈',bg='#00a4df',fg='white',command=creat_feedback).pack(padx=2,pady=2,fill='x')
    def creat_feedback():
        try:
            root.nowtime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            api = Api("")
            table = api.table("", "")
            res = table.create({
                "提交时间": root.nowtime,
                "反馈内容": root.feedback.get('1.0','end-1c'),
                "用户名":getpass.getuser()
            }, typecast=True)
            Dialog(root, text='反馈成功！感谢您的支持！').showinfo()
        except Exception as e:
            Dialog(root, text=f'错误代码:{e}').showerror()
            print(e)

    root.bind('<ButtonRelease-3>',show_menu)
    root.bind('<Control-Shift-N>',new_window)
    root.bind('<Control-Shift-P>',printer)
    root.bind('<Control-s>',save)
    root.bind('<Control-Shift-S>',save_as)
    root.bind('<Control-o>',open_file)
    root.bind('<Control-n>', new_file)
    root.bind('<Control-g>', go_to_line)


    menubar=tk.Menu(root,bg=root.menu_bg,fg=root.menu_fg,activebackground=root.menu_active_bg,activeforeground=root.menu_active_fg,bd=0,relief='flat')
    root.config(menu=menubar)
    file_menu = tk.Menu(menubar, tearoff=False,relief='sunken',bg=root.menu_bg,bd=0,fg=root.menu_fg,activebackground=root.menu_active_bg,activeforeground=root.menu_active_fg)
    edit_menu = tk.Menu(menubar, tearoff=False,relief='sunken',bg=root.menu_bg,bd=0,fg=root.menu_fg,activebackground=root.menu_active_bg,activeforeground=root.menu_active_fg)
    o_menu = tk.Menu(menubar, tearoff=False,relief='sunken',bg=root.menu_bg,bd=0,fg=root.menu_fg,activebackground=root.menu_active_bg,activeforeground=root.menu_active_fg)
    view_menu = tk.Menu(menubar, tearoff=False,relief='sunken',bg=root.menu_bg,bd=0,fg=root.menu_fg,activebackground=root.menu_active_bg,activeforeground=root.menu_active_fg)
    help_menu = tk.Menu(menubar, tearoff=False,relief='sunken',bg=root.menu_bg,bd=0,fg=root.menu_fg,activebackground=root.menu_active_bg,activeforeground=root.menu_active_fg)

    o_menu.add_checkbutton(label='自动换行(W)',variable=root.auto_wrap_var,command=check_wrap)
    o_menu.add_command(label='字体(F)',command=lambda:None)

    view_menu.add_checkbutton(label='状态栏(S)',variable=auto_wrap_var)

    creat_label(root.r_menu,['撤销 Ctrl+Z','剪切 Ctrl+X','复制 Ctrl+C','粘贴 Ctrl+V','删除(Delete)','全选 Ctrl+A','使用Bing搜索'],[undo,cut,copy,paste,clear,select_all,web])
    creat_label(help_menu,['查看帮助','发送反馈'],[None,feedback])
    creat_label(view_menu,['放大 Ctrl + +','缩小 Ctrl + -','恢复默认缩放 Ctrl+O'],[None,None,None])
    creat_label(edit_menu,['撤销 Ctrl+Z','剪切 Ctrl+X','复制 Ctrl+C','粘贴 Ctrl+V','删除(Delete)','全选 Ctrl+A','查找 Ctrl+F','查找下一个 F3','替换 Ctrl+H','转到 Ctrl+G','日期/时间 F5'],[undo,cut,copy,paste,clear,select_all,None,None,None,go_to_line,None])
    creat_label(file_menu,['新建 Ctrl+N','新窗口 Ctrl+Shift+N','打开 Ctrl+O','保存 Ctrl+S','另存为 Ctrl+Shift+S','页面设置','打印 Ctrl+P','退出'],[new_file,new_window,open_file,save,save_as,None,printer,lambda:os._exit(0)])

    add_label(menubar,['文件(F)','编辑(E)','格式(O)','查看(V)','帮助(H)'],[file_menu,edit_menu,o_menu,view_menu,help_menu])

    root.mainloop()

if __name__ == '__main__':
    main()

