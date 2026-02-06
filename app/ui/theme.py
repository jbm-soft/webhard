import tkinter as tk
from tkinter import ttk

def apply_theme(root):
    style = ttk.Style(root)
    try:
        style.theme_use('clam')
    except Exception:
        pass
    style.configure('TButton', padding=8, font=('Malgun Gothic', 10, 'bold'))
    style.configure('TLabel', padding=4, font=('Malgun Gothic', 10))
    style.configure('TEntry', padding=4)
    style.configure('TCombobox', padding=4)
