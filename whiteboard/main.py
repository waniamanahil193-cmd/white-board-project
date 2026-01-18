from tkinter import *
from tkinter import ttk, filedialog
from PIL import Image, ImageGrab
import os

# global variables
current_x = 0
current_y = 0
color = "black"
f_img = None
filename = ""
canvas_image_id = None
image_offset_x = 0
image_offset_y = 0
dragging_image = False
eraser_mode = False

# coordinate functions
def locate_xy(event):
    global current_x, current_y
    current_x = event.x
    current_y = event.y

def addline(event):
    global current_x, current_y, dragging_image, color, eraser_mode
    if dragging_image:
        return

    size = float(get_current_value())

    if eraser_mode:
        x1, y1 = event.x - size/2, event.y - size/2
        x2, y2 = event.x + size/2, event.y + size/2
        items = canvas.find_overlapping(x1, y1, x2, y2)
        for item in items:
            if "drawing" in canvas.gettags(item):
                canvas.delete(item)
    else:
        canvas.create_line(current_x, current_y, event.x, event.y,
                           width=size, fill=color, capstyle=ROUND, smooth=True,
                           tags=("drawing",))
    current_x, current_y = event.x, event.y

# color functions
def select_color(c):
    global color, eraser_mode
    color = c
    eraser_mode = False

def display_pallete():
    colors_list = ["black", "grey", "brown4", "green", "yellow", "red", "orange", "blue", "purple"]
    for i, col in enumerate(colors_list):
        id = colors.create_rectangle(10, 10 + i*30, 30, 30 + i*30, fill=col)
        colors.tag_bind(id, '<Button-1>', lambda e, c=col: select_color(c))

# canvas and image functions
def new_canvas():
    canvas.delete('all')
    display_pallete()

def insert_image():
    global f_img, filename, canvas_image_id, image_offset_x, image_offset_y
    filename = filedialog.askopenfilename(initialdir=os.getcwd(),
                                          title="Select image file",
                                          filetypes=(("PNG files", "*.png"), ("All files", "*.*")))
    if filename:
        f_img = PhotoImage(file=filename)
        canvas_image_id = canvas.create_image(180, 50, image=f_img, anchor='nw', tags=("image",))
        canvas.tag_bind(canvas_image_id, "<Button-1>", start_move_image)
        canvas.tag_bind(canvas_image_id, "<B1-Motion>", move_image)

def start_move_image(event):
    global image_offset_x, image_offset_y, dragging_image
    dragging_image = True
    coords = canvas.coords(canvas_image_id)
    image_offset_x = event.x - coords[0]
    image_offset_y = event.y - coords[1]

def move_image(event):
    global canvas_image_id, image_offset_x, image_offset_y
    if canvas_image_id:
        new_x = event.x - image_offset_x
        new_y = event.y - image_offset_y
        canvas.coords(canvas_image_id, new_x, new_y)

def toggle_eraser():
    global eraser_mode
    eraser_mode = not eraser_mode
    print("Eraser activated" if eraser_mode else "Pencil activated")

def delete_image():
    global canvas_image_id
    if canvas_image_id:
        canvas.delete(canvas_image_id)
        canvas_image_id = None
        print("Image deleted")

# --- New function to save the canvas ---
def save_canvas():
    # Ask user for filename
    save_path = filedialog.asksaveasfilename(defaultextension=".png",
                                             filetypes=[("PNG files","*.png"), ("All files","*.*")])
    if save_path:
        # get canvas coordinates relative to screen
        x = root.winfo_rootx() + canvas.winfo_x()
        y = root.winfo_rooty() + canvas.winfo_y()
        x1 = x + canvas.winfo_width()
        y1 = y + canvas.winfo_height()
        # grab the canvas area
        ImageGrab.grab().crop((x, y, x1, y1)).save(save_path)
        print(f"Saved drawing as {save_path}")

# main window
root = Tk()
root.title("WHITE BOARD")
root.geometry("950x600")
root.config(bg="#f2f3f5")
root.resizable(False, False)

# icon
image_icon = PhotoImage(file="images/logo.png")
root.iconphoto(False, image_icon)

# sidebar images
colorbox = PhotoImage(file="images/color section.png")
Label(root, image=colorbox, bg="#f2f3f5").place(x=10, y=40)

eraser_img = PhotoImage(file="images/eraser.png")
Button(root, image=eraser_img, bg="#f2f3f5", command=toggle_eraser).place(x=30, y=360)

import_img = PhotoImage(file="images/addimage.png")
Button(root, image=import_img, bg="white", command=insert_image).place(x=30, y=400)

delete_img_btn = Button(root, text="Delete", bg="#f2f3f5", command=delete_image) 
delete_img_btn.place(x=30, y=450)

save_btn = Button(root, text="Save", bg="#f2f3f5", command=save_canvas)
save_btn.place(x=30, y=20)

# color palette canvas
colors = Canvas(root, bg="#fff", width=37, height=300, bd=0)
colors.place(x=30, y=60)
display_pallete()

# main drawing canvas
canvas = Canvas(root, width=930, height=500, background="white", cursor="hand2")
canvas.place(x=100, y=10)
canvas.bind('<Button-1>', locate_xy)
canvas.bind('<B1-Motion>', addline)

def reset_drag():
    global dragging_image
    dragging_image = False
canvas.bind("<ButtonRelease-1>", lambda e: reset_drag())

# slider
current_value = DoubleVar()
def get_current_value():
    return '{:.2f}'.format(current_value.get())
def slider_changed(event):
    value_label.configure(text=get_current_value())
slider = ttk.Scale(root, from_=0, to=100, orient="horizontal",
                   command=slider_changed, variable=current_value)
slider.place(x=30, y=530)
value_label = ttk.Label(root, text=get_current_value())
value_label.place(x=27, y=550)

root.mainloop()
