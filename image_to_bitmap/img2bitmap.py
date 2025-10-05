import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageOps, ImageFilter

import numpy as np

# Global to store current image size
current_image_size = (0, 0)

# Function to convert the image to hexadecimal bitmap
def convert_to_hex_bitmap(image_path, bg_color):
    try:
        global current_image_size

        # Open the image
        img = Image.open(image_path)

        # Handle transparency
        if img.mode == 'RGBA':
            img = img.convert('RGBA')
            datas = img.getdata()
            new_data = []
            for item in datas:
                if item[3] == 0:
                    new_color = (255, 255, 255) if bg_color == 'white' else (0, 0, 0)
                    new_data.append(new_color)
                else:
                    new_data.append(item[:3])
            img = Image.new("RGB", img.size)
            img.putdata(new_data)

        # Convert to grayscale
        img = img.convert('L')

        # Do NOT resize – keep original size

        img = img.filter(ImageFilter.SHARPEN)

        # Apply thresholding to convert to black and white
        threshold = 160
        img = img.point(lambda p: 255 if p > threshold else 0)

        # Invert image if needed
        if bg_color == 'white':
            img = ImageOps.invert(img)

        # Convert image to numpy array
        img_data = np.array(img)

        width, height = img.size
        current_image_size = (width, height)

        # Warn if width not divisible by 8
        if width % 8 != 0:
            messagebox.showwarning("Warning", f"Image width ({width}px) is not divisible by 8. Output may be padded.")

        hex_bitmap = []

        # Loop through rows to generate hex
        for row in img_data:
            byte = 0
            hex_row = []
            for i, pixel in enumerate(row):
                if pixel == 255:
                    byte |= 1 << (7 - (i % 8))
                if (i + 1) % 8 == 0 or i == len(row) - 1:
                    hex_row.append(f"0x{byte:02x}")
                    byte = 0
            hex_bitmap.append(", ".join(hex_row) + ",")  # Each line ends with comma

        return hex_bitmap
    except Exception as e:
        messagebox.showerror("Error", f"Failed to convert image: {e}")
        return None

# Function to preview the image and show hex bitmap in scrollable box
def preview_image():
    try:
        image_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif")])
        if image_path:
            # Load image to display preview
            img = Image.open(image_path)

            # Resize the image to fit within the preview (max 300x300)
            img = img.resize((min(300, img.width), min(300, img.height)), Image.NEAREST)
            img_preview = ImageTk.PhotoImage(img)

            preview_label.config(image=img_preview)
            preview_label.image = img_preview  # Keep reference to avoid garbage collection

            # Update the bitmap details
            hex_bitmap = convert_to_hex_bitmap(image_path, bg_color_var.get())

            if hex_bitmap:
                hex_bitmap_text = "\n".join(hex_bitmap)
                bitmap_text_box.delete(1.0, tk.END)  # Clear the text box before updating
                bitmap_text_box.insert(tk.END, hex_bitmap_text)  # Insert the new hex data

    except Exception as e:
        messagebox.showerror("Error", f"Error in previewing image: {e}")

# Function to save the bitmap to a file
def save_bitmap():
    try:
        global current_image_size

        hex_bitmap_str = bitmap_text_box.get(1.0, tk.END)
        if hex_bitmap_str.strip():
            file_path = filedialog.asksaveasfilename(defaultextension=".h", filetypes=[("Header Files", "*.h")])
            if file_path:
                with open(file_path, 'w') as f:
                    width, height = current_image_size
                    f.write("#ifndef IMAGE_BITMAP_H\n")
                    f.write("#define IMAGE_BITMAP_H\n\n")
                    f.write(f"#define IMAGE_WIDTH {width}\n")
                    f.write(f"#define IMAGE_HEIGHT {height}\n\n")
                    f.write("const uint8_t image_bitmap[] PROGMEM = {\n")
                    for row in hex_bitmap_str.strip().splitlines():
                        f.write("  " + row + "\n")
                    f.write("};\n\n")
                    f.write("#endif // IMAGE_BITMAP_H\n")
                messagebox.showinfo("Saved", f"Bitmap saved successfully as {file_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save bitmap: {e}")

# ---------- GUI Code ----------
root = tk.Tk()
root.title("Image to Bitmap Converter")
root.geometry("640x700")
root.config(bg='#1e2a47')  # Dark blue background

# Header
header_label = tk.Label(root, text="Image to Bitmap Converter", font=("Helvetica", 16, "bold"), fg="white", bg="#1e2a47")
header_label.pack(pady=15)

# Image preview
preview_frame = tk.Frame(root, bg='#1e2a47')
preview_frame.pack(pady=10, padx=10)
preview_label = tk.Label(preview_frame, bg="#1e2a47")
preview_label.pack(pady=10)

# Background color option
bg_color_var = tk.StringVar(value='black')
bg_color_label = tk.Label(root, text="Select Background Color:", font=("Arial", 12), fg="white", bg="#1e2a47")
bg_color_label.pack()
bg_color_menu = tk.OptionMenu(root, bg_color_var, "black", "white")
bg_color_menu.config(bg="#4285F4", fg="white", font=("Arial", 12))
bg_color_menu.pack(pady=5)

# Browse Button
browse_button = tk.Button(root, text="Browse Image", command=preview_image, font=("Arial", 12), fg="white", bg="#4285F4", relief="flat", padx=10, pady=5)
browse_button.pack(pady=15)

# Save Button
save_button = tk.Button(root, text="Save Bitmap", command=save_bitmap, font=("Arial", 12), fg="white", bg="#34A853", relief="flat", padx=10, pady=5)
save_button.pack(pady=10)

# Bitmap output text box
bitmap_text_box = tk.Text(root, height=20, width=80, wrap=tk.WORD, font=("Courier", 10), fg="white", bg="#1e2a47", bd=1, relief="solid")
bitmap_text_box.pack(pady=10, padx=10)

# Start main loop
root.mainloop()
