"""Read-only SQLite schema viewer used for genuine database screenshots."""
import sqlite3
import tkinter as tk
from tkinter import ttk
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
database = ROOT / 'database-v3/atelier_v3_schema.db'
connection = sqlite3.connect(database.as_uri()+'?mode=ro', uri=True)
app = tk.Tk()
app.title('Atelier V3 - SQLite database inspection')
app.geometry('1400x900+40+30')
tk.Label(app, text='ATELIER FASHION | V3 database schema', font=('Segoe UI',20,'bold')).pack(anchor='w',padx=20,pady=12)
tk.Label(app,text=str(database),font=('Consolas',11)).pack(anchor='w',padx=20)
tk.Label(app,text='Read-only connection | SQLite '+sqlite3.sqlite_version+' | generated schema, no customer data').pack(anchor='w',padx=20,pady=8)
panes=tk.PanedWindow(app,orient='horizontal');panes.pack(fill='both',expand=True,padx=20,pady=10)
left=tk.Frame(panes); right=tk.Frame(panes);panes.add(left,minsize=280);panes.add(right,minsize=1050)
names=[r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
tk.Label(left,text=f'TABLES ({len(names)})',font=('Segoe UI',12,'bold')).pack(anchor='w')
listing=tk.Listbox(left,font=('Consolas',12),exportselection=False);listing.pack(fill='both',expand=True)
for name in names:listing.insert('end',name)
title=tk.Label(right,font=('Segoe UI',14,'bold'));title.pack(anchor='w',pady=6)
ddl=tk.Text(right,font=('Consolas',12),wrap='none',height=25);ddl.pack(fill='both',expand=True)
status=tk.Label(right,font=('Consolas',11));status.pack(anchor='w',pady=8)
def select(event=None):
    selected=listing.curselection()
    if not selected:return
    name=names[selected[0]]
    sql=connection.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?",(name,)).fetchone()[0]
    fk=connection.execute(f'PRAGMA foreign_key_list("{name}")').fetchall()
    title.config(text=name+' | CREATE TABLE / foreign keys')
    ddl.config(state='normal');ddl.delete('1.0','end');ddl.insert('end',sql+';\n\n-- PRAGMA foreign_key_list\n')
    for row in fk:ddl.insert('end',f'-- {row[3]} -> {row[2]}.{row[4]}\n')
    ddl.config(state='disabled')
    integrity=connection.execute('PRAGMA integrity_check').fetchone()[0]
    status.config(text=f'integrity_check: {integrity} | foreign_key_check: {len(connection.execute("PRAGMA foreign_key_check").fetchall())} violations')
listing.bind('<<ListboxSelect>>',select)
listing.selection_set(names.index('order_lines'));select()
def capture():
    import pyautogui
    app.update_idletasks()
    app.lift()
    app.update()
    app.after(1200, lambda: pyautogui.screenshot(region=(app.winfo_rootx(),app.winfo_rooty(),app.winfo_width(),app.winfo_height())).save(str(ROOT/'report-v3/assets/database-order-lines.png')))
app.after(1200, capture)
app.mainloop()
