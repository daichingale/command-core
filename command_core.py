"""Run a fixed set of local PC checks and save the results on request."""

from datetime import datetime
from pathlib import Path
import platform
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


CHECKS = (
    ('system', 'OS・Python'),
    ('disk', '選択したフォルダーがあるドライブの空き容量'),
    ('tools', '開発ツールがPATHにあるか'),
)
TOOLS = ('git', 'node', 'ffmpeg', 'tesseract', 'ollama', 'opencode')
GIB = 1024 ** 3


def system_check():
    return [
        f'OS: {platform.system()} {platform.release()}',
        f'アーキテクチャ: {platform.machine()}',
        f'Python: {platform.python_version()}',
    ]


def disk_check(folder):
    path = Path(folder).expanduser()
    if not path.is_dir():
        raise ValueError('確認するフォルダーを選択してください。')
    total, used, free = shutil.disk_usage(path)
    return [
        f'フォルダー: {path}',
        f'空き: {free / GIB:,.1f} GiB',
        f'使用済み: {used / GIB:,.1f} GiB / 全体: {total / GIB:,.1f} GiB',
    ]


def tools_check():
    return [f'{name}: {"あり" if shutil.which(name) else "見つかりません"}' for name in TOOLS]


def make_report(selected, folder):
    lines = ['Command Core 診断レポート', datetime.now().astimezone().isoformat(timespec='seconds')]
    checks = {'system': system_check, 'disk': lambda: disk_check(folder), 'tools': tools_check}
    for key, label in CHECKS:
        if key not in selected:
            continue
        lines.extend(('', f'［{label}］'))
        try:
            lines.extend(checks[key]())
        except (OSError, ValueError):
            lines.append('確認できませんでした。フォルダーの場所とアクセス権を確認してください。')
    return '\n'.join(lines) + '\n'


def save_report(path, report):
    with Path(path).open('x', encoding='utf-8') as output:
        output.write(report)


class CommandCore(ttk.Frame):
    def __init__(self, root):
        super().__init__(root, padding=20)
        self.root = root
        self.report = ''
        self.folder = tk.StringVar(value=str(Path.home()))
        self.status = tk.StringVar(value='確認する項目を選択してください。')
        self.selected = {key: tk.BooleanVar(value=True) for key, _ in CHECKS}
        self.pack(fill='both', expand=True)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(4, weight=1)

        ttk.Label(self, text='Command Core', font=('Segoe UI', 18, 'bold')).grid(sticky='w')
        options = ttk.LabelFrame(self, text='確認する項目', padding=10)
        options.grid(row=1, column=0, sticky='ew', pady=(12, 8))
        for key, label in CHECKS:
            ttk.Checkbutton(options, text=label, variable=self.selected[key]).pack(anchor='w')
        folder_row = ttk.Frame(self)
        folder_row.grid(row=2, column=0, sticky='ew')
        ttk.Label(folder_row, text='確認するフォルダー').pack(side='left', padx=(0, 8))
        ttk.Entry(folder_row, textvariable=self.folder, state='readonly').pack(side='left', fill='x', expand=True)
        ttk.Button(folder_row, text='選択…', command=self.choose_folder).pack(side='left', padx=(8, 0))
        actions = ttk.Frame(self)
        actions.grid(row=3, column=0, sticky='ew', pady=12)
        ttk.Button(actions, text='確認する', command=self.run_checks).pack(side='left')
        self.save = ttk.Button(actions, text='結果を保存…', command=self.choose_save, state='disabled')
        self.save.pack(side='left', padx=(8, 0))
        result = ttk.Frame(self)
        result.grid(row=4, column=0, sticky='nsew')
        self.output = tk.Text(result, height=14, wrap='word', state='disabled', padx=10, pady=8)
        scroll = ttk.Scrollbar(result, orient='vertical', command=self.output.yview)
        self.output.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        self.output.pack(side='left', fill='both', expand=True)
        ttk.Label(self, textvariable=self.status).grid(row=5, column=0, sticky='w', pady=(8, 0))

    def choose_folder(self):
        path = filedialog.askdirectory(parent=self.root, initialdir=self.folder.get(), mustexist=True)
        if path:
            self.folder.set(path)

    def run_checks(self):
        checked = [key for key, flag in self.selected.items() if flag.get()]
        if not checked:
            self.status.set('確認する項目を1つ以上選択してください。')
            return
        self.report = make_report(checked, self.folder.get())
        self.output.configure(state='normal')
        self.output.delete('1.0', 'end')
        self.output.insert('1.0', self.report)
        self.output.configure(state='disabled')
        self.save.configure(state='normal')
        self.status.set('確認が完了しました。')

    def choose_save(self):
        path = filedialog.asksaveasfilename(parent=self.root, title='診断レポートを保存',
                                           initialfile='command-core-report.txt', defaultextension='.txt',
                                           filetypes=[('テキスト', '*.txt')])
        if not path:
            return
        try:
            save_report(path, self.report)
        except FileExistsError:
            messagebox.showwarning('Command Core', '別のファイル名を指定してください。', parent=self.root)
        except OSError:
            messagebox.showerror('Command Core', '保存できませんでした。保存先を確認してください。', parent=self.root)
        else:
            self.status.set('診断レポートを保存しました。')


def main():
    root = tk.Tk()
    root.title('Command Core')
    root.minsize(560, 440)
    CommandCore(root)
    root.mainloop()


if __name__ == '__main__':
    main()
