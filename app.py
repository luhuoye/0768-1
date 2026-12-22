import tkinter as tk
from tkinter import ttk,messagebox,filedialog
from tkinter import font as tkfont
import sqlite3,pathlib,sys,json,urllib.request,subprocess,time,threading
from license import device_id,verify
ROOT=pathlib.Path(sys.executable).parent if getattr(sys,'frozen',False) else pathlib.Path(__file__).parent
DATA=pathlib.Path.home()/'Documents'/'xiaoshengqi'; DATA.mkdir(parents=True,exist_ok=True)
db=sqlite3.connect(DATA/'history.db'); db.execute('create table if not exists history(id integer primary key, created text default current_timestamp,prompt text,answer text)'); db.execute('create table if not exists used(nonce text primary key)'); db.execute('create table if not exists state(key text primary key,value text)'); db.commit()
def state(k,default=''):
    r=db.execute('select value from state where key=?',(k,)).fetchone(); return r[0] if r else default
def setstate(k,v): db.execute('insert or replace into state values(?,?)',(k,str(v)))
root=tk.Tk(); root.title('小生器 · 小说写作工作台'); root.geometry('1100x760'); root.minsize(850,600)
try: root.iconbitmap(str(ROOT/'0768-1.ico') if not getattr(sys,'frozen',False) else str(pathlib.Path(sys._MEIPASS)/'0768-1.ico'))
except tk.TclError: pass
style=ttk.Style(); style.theme_use('clam'); style.configure('TButton',padding=8); style.configure('TNotebook.Tab',padding=(18,10)); style.configure('Title.TLabel',font=('Microsoft YaHei UI',18,'bold')); style.configure('TLabel',font=('Microsoft YaHei UI',10)); style.configure('TFrame',background='#f3f5f8'); style.configure('TLabel',background='#f3f5f8'); style.configure('TLabelframe',background='#f3f5f8'); style.configure('TLabelframe.Label',background='#f3f5f8')
header=ttk.Frame(root,padding=14); header.pack(fill='x'); ttk.Label(header,text='小生器 · 小说写作工作台',style='Title.TLabel').pack(side='left'); status=tk.StringVar(value='就绪'); ttk.Label(header,textvariable=status).pack(side='right')
tabs=ttk.Notebook(root); tabs.pack(fill='both',expand=True,padx=12,pady=8)
write=ttk.Frame(tabs,padding=12); hist=ttk.Frame(tabs,padding=12); settings=ttk.Frame(tabs,padding=12); tabs.add(write,text='写作'); tabs.add(hist,text='历史记录'); tabs.add(settings,text='设备与授权')
proc=None; busy=False; test=False; closing=False
try: device=device_id()
except Exception: device=''; status.set('无法读取设备 ID')
blocked=lambda: float(state('ban_until','0'))>time.time()
def copy_id():
    root.clipboard_clear(); root.clipboard_append(device); status.set('设备 ID 已复制')
box=ttk.LabelFrame(settings,text='本机设备 ID',padding=12); box.pack(fill='x',pady=8); ttk.Entry(box,textvariable=tk.StringVar(value=device),state='readonly').pack(fill='x'); ttk.Button(box,text='复制设备 ID',command=copy_id).pack(anchor='e')
act=ttk.LabelFrame(settings,text='一次性授权',padding=12); act.pack(fill='x',pady=8); action=tk.StringVar(value='test'); ttk.Radiobutton(act,text='进入测试模式（本次会话）',variable=action,value='test').pack(anchor='w'); ttk.Radiobutton(act,text='解除本机封禁',variable=action,value='unlock').pack(anchor='w'); code=ttk.Entry(act); code.pack(fill='x',pady=8)
mode=tk.StringVar(value='普通模式'); ttk.Label(act,textvariable=mode).pack(anchor='w')
def activate():
    global test
    if busy: messagebox.showwarning('提示','请等待生成结束'); return
    nonce=verify(code.get(),device,action.get()) if device else None
    if not nonce or db.execute('select 1 from used where nonce=?',(nonce,)).fetchone(): messagebox.showerror('授权失败','激活码无效、过期、已使用或不匹配'); return
    if action.get()=='test' and blocked(): messagebox.showerror('授权失败','请先解除封禁'); return
    try:
        with db:
            db.execute('insert into used values(?)',(nonce,))
            if action.get()=='unlock': setstate('ban_until',0); setstate('strikes',0)
        if action.get()=='test': test=True; editor.delete('1.0','end'); out.delete('1.0','end'); mode.set('测试模式（内容不可保存）'); status.set(mode.get())
        code.delete(0,'end'); messagebox.showinfo('授权','授权成功')
    except sqlite3.Error as e: messagebox.showerror('授权失败',str(e))
ttk.Button(act,text='验证并使用',command=activate).pack(anchor='e')
bar=ttk.Frame(write); bar.pack(fill='x'); ttk.Label(bar,text='写作指令').pack(side='left');
editor=tk.Text(write,height=8,wrap='word',font=('Microsoft YaHei UI',12),undo=True); editor.pack(fill='both',expand=True,pady=8)
tool=ttk.Frame(write); tool.pack(fill='x'); ttk.Label(tool,text='生成结果').pack(side='left');
out=tk.Text(write,height=15,wrap='word',font=('Microsoft YaHei UI',12)); out.pack(fill='both',expand=True,pady=8)
def request(prompt):
    global proc
    model=ROOT/'models'/'Qwen2.5-14B-Instruct-Q5_K_M.gguf'; exe=ROOT/'tools'/'llama-server.exe'
    if not model.exists() or not exe.exists(): raise RuntimeError('缺少模型或推理程序，请检查构建产物')
    if proc is None or proc.poll() is not None:
        proc=subprocess.Popen([str(exe),'-m',str(model),'--host','127.0.0.1','--port','18765','-c','4096'],cwd=str(exe.parent),creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    for _ in range(180):
        try: urllib.request.urlopen('http://127.0.0.1:18765/health',timeout=2).close(); break
        except Exception:
            if proc.poll() is not None: raise RuntimeError('推理程序启动失败')
            time.sleep(1)
    else: raise RuntimeError('模型启动超时')
    data=json.dumps({'model':'local','messages':[{'role':'system','content':'你是中文小说写作助手，协助续写、扩写、润色、改写、生成大纲与人物设定。'},{'role':'user','content':prompt}],'max_tokens':1500}).encode()
    req=urllib.request.Request('http://127.0.0.1:18765/v1/chat/completions',data=data,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=600) as r: return json.load(r)['choices'][0]['message']['content']
def generate():
    global busy
    if busy or blocked(): return
    p=editor.get('1.0','end').strip()
    if not p:return
    busy=True; gen.config(state='disabled'); status.set('模型运行中')
    def work():
        try: a=request(p); err=None
        except Exception as e: a=''; err=str(e)
        if not closing: root.after(0,lambda:finish(p,a,err))
    threading.Thread(target=work,daemon=True).start()
def finish(p,a,err):
    global busy
    busy=False; gen.config(state='normal'); status.set(mode.get() if test else '就绪')
    if err: messagebox.showerror('生成失败',err); return
    out.delete('1.0','end'); out.insert('end',a)
    if not test: db.execute('insert into history(prompt,answer) values(?,?)',(p,a)); db.commit(); refresh()
def export_novel():
    if test:
        messagebox.showwarning('测试模式','测试模式不允许导出。'); return
    content=out.get('1.0','end-1c')
    if not content.strip(): messagebox.showinfo('提示','没有可保存的小说正文。'); return
    path=filedialog.asksaveasfilename(title='保存小说',defaultextension='.txt',filetypes=[('纯文本','*.txt'),('Markdown','*.md'),('Word 文档','*.docx'),('网页','*.html'),('PDF','*.pdf')])
    if not path:return
    try:
        from export_novel import save_novel
        save_novel(path,content)
        status.set('小说已保存')
    except Exception as e: messagebox.showerror('保存失败',str(e))
ttk.Button(tool,text='保存小说',command=export_novel).pack(side='right')
gen=ttk.Button(tool,text='生成',command=generate); gen.pack(side='right'); ttk.Button(tool,text='清空结果',command=lambda:out.delete('1.0','end')).pack(side='right')
query=tk.StringVar(); ttk.Label(hist,text='搜索历史指令或正文').pack(anchor='w'); ttk.Entry(hist,textvariable=query).pack(fill='x',pady=6)
tree=ttk.Treeview(hist,columns=('time','prompt'),show='headings',height=9); tree.heading('time',text='时间'); tree.heading('prompt',text='指令'); tree.column('time',width=160,stretch=False); tree.pack(fill='both',expand=True)
detail=tk.Text(hist,height=10,wrap='word'); detail.pack(fill='both',expand=True,pady=8)
def refresh(*args):
    tree.delete(*tree.get_children()); q='%'+query.get()+'%'
    for i,t,p in db.execute('select id,created,prompt from history where prompt like ? or answer like ? order by id desc',(q,q)): tree.insert('','end',iid=str(i),values=(t,p[:100]))
def show(e=None):
    if not tree.selection():return
    row=db.execute('select prompt,answer from history where id=?',(tree.selection()[0],)).fetchone()
    if row: detail.delete('1.0','end'); detail.insert('end',row[0]+'\n\n'+row[1])
tree.bind('<<TreeviewSelect>>',show); query.trace_add('write',refresh); refresh()
def close():
    global closing
    closing=True
    if proc and proc.poll() is None: proc.terminate()
    db.close(); root.destroy()
def restrict(event=None):
    if test:
        messagebox.showwarning('测试模式','测试模式不允许复制或剪切。')
        return 'break'
for widget in (editor,out,detail):
    for event in ('<Control-c>','<Control-x>','<<Copy>>','<<Cut>>'):
        widget.bind(event,restrict)
root.protocol('WM_DELETE_WINDOW',close)
if blocked():
    tabs.select(settings); messagebox.showwarning('设备限制','本机已被限制使用，请输入解禁激活码。')
    tabs.tab(write,state='disabled'); tabs.tab(hist,state='disabled')
    def activate_unlock():
        activate()
        if not blocked(): tabs.tab(write,state='normal'); tabs.tab(hist,state='normal')
    # replace command via a separate unlock control
    ttk.Button(act,text='验证解禁并恢复写作',command=lambda:(action.set('unlock'),activate_unlock())).pack(anchor='e')
root.mainloop()
