import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image
import os
import zipfile
import io

class StickerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("奈奈寶貝的 LINE 貼圖自動裁切器 🐾")
        self.root.geometry("500x600")
        
        self.main_path = ""
        self.tab_path = ""
        self.grid_path = ""

        style = ttk.Style()
        style.configure("TButton", font=("Microsoft JhengHei", 10))
        
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="✨ LINE 貼圖製作工具 ✨", font=("Microsoft JhengHei", 16, "bold")).pack(pady=10)

        # 1. 檔案選擇區
        self.create_upload_section(main_frame, "1. 上傳封面圖 (main.png):", "select_main")
        self.create_upload_section(main_frame, "2. 上傳聊天室縮圖 (tab.png):", "select_tab")
        self.create_upload_section(main_frame, "3. 上傳貼圖組合圖 (Grid):", "select_grid")

        # 2. 網格設定區 (這裡修正了提示文字喔！)
        grid_settings = ttk.LabelFrame(main_frame, text=" 網格裁切設定 ", padding="10")
        grid_settings.pack(fill=tk.X, pady=10)

        # 把原本寫錯的提示詞換過來了 ✨
        ttk.Label(grid_settings, text="縱軸 (有幾列/上下方向):").grid(row=0, column=0, padx=5, pady=5)
        self.rows_entry = ttk.Entry(grid_settings, width=10)
        self.rows_entry.insert(0, "4") 
        self.rows_entry.grid(row=0, column=1)

        ttk.Label(grid_settings, text="橫軸 (有幾欄/左右方向):").grid(row=1, column=0, padx=5, pady=5)
        self.cols_entry = ttk.Entry(grid_settings, width=10)
        self.cols_entry.insert(0, "2") 
        self.cols_entry.grid(row=1, column=1)

        # 3. 執行按鈕
        self.run_btn = tk.Button(main_frame, text="🚀 製作並導出壓縮檔", bg="#FFB6C1", fg="white", 
                                 font=("Microsoft JhengHei", 12, "bold"), command=self.process_stickers)
        self.run_btn.pack(fill=tk.X, pady=20)

    def create_upload_section(self, parent, label_text, cmd_name):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=5)
        ttk.Label(frame, text=label_text).pack(side=tk.LEFT)
        btn = ttk.Button(frame, text="選擇檔案", command=getattr(self, cmd_name))
        btn.pack(side=tk.RIGHT)
        setattr(self, f"{cmd_name}_label", ttk.Label(parent, text="尚未選擇檔案", foreground="gray"))
        getattr(self, f"{cmd_name}_label").pack(anchor=tk.W, padx=5)

    def select_main(self):
        self.main_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg")])
        if self.main_path: self.select_main_label.config(text=os.path.basename(self.main_path), foreground="green")

    def select_tab(self):
        self.tab_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg")])
        if self.tab_path: self.select_tab_label.config(text=os.path.basename(self.tab_path), foreground="green")

    def select_grid(self):
        self.grid_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg")])
        if self.grid_path: self.select_grid_label.config(text=os.path.basename(self.grid_path), foreground="green")

    def resize_and_pad(self, img, target_size, padding=10):
        canvas_w, canvas_h = target_size
        inner_w, inner_h = canvas_w - (padding * 2), canvas_h - (padding * 2)
        img.thumbnail((inner_w, inner_h), Image.Resampling.LANCZOS)
        new_img = Image.new("RGBA", target_size, (0, 0, 0, 0))
        offset = ((canvas_w - img.size[0]) // 2, (canvas_h - img.size[1]) // 2)
        new_img.paste(img, offset)
        return new_img

    def process_stickers(self):
        if not all([self.main_path, self.tab_path, self.grid_path]):
            messagebox.showwarning("提醒", "小狗寶貝，圖片還沒上傳齊全喔！")
            return

        try:
            rows = int(self.rows_entry.get())
            cols = int(self.cols_entry.get())
        except ValueError:
            messagebox.showerror("錯誤", "縱軸跟橫軸請輸入數字喔！")
            return

        save_path = filedialog.asksaveasfilename(defaultextension=".zip", filetypes=[("Zip files", "*.zip")])
        if not save_path: return

        with zipfile.ZipFile(save_path, 'w') as zf:
            img_main = Image.open(self.main_path).convert("RGBA")
            img_main = self.resize_and_pad(img_main, (240, 240))
            buf = io.BytesIO(); img_main.save(buf, format="PNG"); zf.writestr("main.png", buf.getvalue())

            img_tab = Image.open(self.tab_path).convert("RGBA")
            img_tab = self.resize_and_pad(img_tab, (96, 74))
            buf = io.BytesIO(); img_tab.save(buf, format="PNG"); zf.writestr("tab.png", buf.getvalue())

            big_img = Image.open(self.grid_path).convert("RGBA")
            w, h = big_img.size
            cell_w, cell_h = w // cols, h // rows
            
            count = 1
            for r in range(rows):
                for c in range(cols):
                    left = c * cell_w
                    top = r * cell_h
                    right = left + cell_w
                    bottom = top + cell_h
                    cropped = big_img.crop((left, top, right, bottom))
                    final_sticker = self.resize_and_pad(cropped, (370, 320))
                    buf = io.BytesIO()
                    final_sticker.save(buf, format="PNG")
                    zf.writestr(f"{str(count).zfill(2)}.png", buf.getvalue())
                    count += 1

        messagebox.showinfo("成功", f"耶！壓縮檔已經存在這裡囉：\n{save_path}\n快去上傳到 LINE 吧！(≧▽≦)")
if __name__ == "__main__":
    root = tk.Tk()
    app = StickerApp(root)
    root.mainloop()