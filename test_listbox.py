#!/usr/bin/python3
import tkinter as tk

# create the root window
root = tk.Tk()
root.title("Listbox")


# create a list box
langs = ("Java", "C#", "C", "C++", "Python", "Go", "JavaScript", "PHP", "Swift")

var = tk.Variable(value=langs)

listbox = tk.Listbox(root, listvariable=var, height=6, selectmode=tk.EXTENDED)

listbox.pack()


def items_selected(event):
    # get all selected indices
    selected_indices = listbox.curselection()
    # get selected items
    selected_langs = ",".join([listbox.get(i) for i in selected_indices])
    print(selected_langs)


listbox.bind("<<ListboxSelect>>", items_selected)

root.mainloop()
