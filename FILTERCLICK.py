import cv2
import numpy as np
from tkinter import Tk, Label, filedialog, ttk, Frame
from PIL import Image, ImageTk

class PhotoFilterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("FilterClick")

        self.root.geometry("800x600")
        self.root.resizable(False, False)

        self.style = ttk.Style()
        self.style.theme_use('clam')

        self.image = None
        self.filtered_image = None

        # Frame for buttons
        self.btn_frame = Frame(root)
        self.btn_frame.pack(pady=10)

        self.capture_btn = ttk.Button(self.btn_frame, text="Capture Photo", command=self.capture_photo)
        self.capture_btn.grid(row=0, column=0, padx=5)

        self.upload_btn = ttk.Button(self.btn_frame, text="Upload Photo", command=self.upload_photo)
        self.upload_btn.grid(row=0, column=1, padx=5)

        self.save_btn = ttk.Button(self.btn_frame, text="Save Image", command=self.save_image)
        self.save_btn.grid(row=0, column=2, padx=5)
        self.save_btn['state'] = 'disabled'

        # Frame for filter buttons
        self.filter_frame = Frame(root)
        self.filter_frame.pack(pady=10)

        self.filters = {
        "Original": self.apply_original,
        "Sketch": self.apply_sketch,
        "Vintage": self.apply_vintage,
        "Sepia": self.apply_sepia,
        "Blur": self.apply_blur,
        "Negative": self.apply_negative
        }

        col = 0
        for filter_name in self.filters:
            btn = ttk.Button(self.filter_frame, text=filter_name, command=lambda f=filter_name: self.apply_filter(f))
            btn.grid(row=0, column=col, padx=5)
            col += 1

        # Slider for filter intensity
        self.intensity_label = ttk.Label(self.root, text="Filter Intensity")
        self.intensity_label.pack()

        # Frame for intensity slider and labels
        self.intensity_frame = Frame(self.root)
        self.intensity_frame.pack(pady=5)

        self.low_label = ttk.Label(self.intensity_frame, text="Low")
        self.low_label.pack(side='left')

        self.intensity_slider = ttk.Scale(self.intensity_frame, from_=0, to=100, orient='horizontal', command=self.on_intensity_change)
        self.intensity_slider.set(100)  # default 100%
        self.intensity_slider.pack(side='left', fill='x', expand=True, padx=5)

        self.high_label = ttk.Label(self.intensity_frame, text="High")
        self.high_label.pack(side='left')

        # Label to display image
        self.image_label = Label(root)
        self.image_label.pack(pady=10)

    def capture_photo(self):
        # Open a new window to show live camera feed and capture on button click
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Cannot open camera")
            return

        from tkinter import Toplevel
        cam_window = Toplevel(self.root)
        cam_window.title("Camera - Press Capture to take photo")
        cam_window.geometry("640x520")
        cam_window.resizable(False, False)

        lmain = Label(cam_window)
        lmain.pack()

        def show_frame():
            ret, frame = cap.read()
            if ret:
                cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(cv2image)
                imgtk = ImageTk.PhotoImage(image=img)
                cam_window.imgtk = imgtk  # keep reference to avoid garbage collection
                lmain.configure(image=imgtk)
            lmain.after(10, show_frame)

        def capture_and_close():
            ret, frame = cap.read()
            if ret:
                self.image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.filtered_image = self.image.copy()
                self.show_image(self.filtered_image)
                self.save_btn['state'] = 'normal'
            cap.release()
            cam_window.destroy()

        capture_btn = ttk.Button(cam_window, text="Capture", command=capture_and_close)
        capture_btn.pack(pady=10)

        show_frame()

    def upload_photo(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png")])
        if file_path:
            img = cv2.imread(file_path)
            if img is not None:
                self.image = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                self.filtered_image = self.image.copy()
                self.show_image(self.filtered_image)
                self.save_btn['state'] = 'normal'

    def save_image(self):
        if self.filtered_image is not None:
            file_path = filedialog.asksaveasfilename(defaultextension=".png",
                                                     filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg;*.jpeg")])
            if file_path:
                img_to_save = cv2.cvtColor(self.filtered_image, cv2.COLOR_RGB2BGR)
                cv2.imwrite(file_path, img_to_save)

    def show_image(self, img):
        im = Image.fromarray(img)
        # Preserve aspect ratio while resizing to fit within 600x400
        max_width, max_height = 600, 400
        original_width, original_height = im.size
        ratio = min(max_width / original_width, max_height / original_height)
        new_size = (int(original_width * ratio), int(original_height * ratio))
        im = im.resize(new_size, Image.Resampling.LANCZOS)
        imgtk = ImageTk.PhotoImage(image=im)
        self.image_label.imgtk = imgtk
        self.image_label.configure(image=imgtk)

    def apply_filter(self, filter_name):
        if self.image is None:
            return
        self.current_filter = filter_name
        filter_func = self.filters.get(filter_name, self.apply_original)
        intensity = self.intensity_slider.get() / 100.0
        self.filtered_image = filter_func(intensity)
        self.show_image(self.filtered_image)

    def on_intensity_change(self, event=None):
        if self.image is None or not hasattr(self, 'current_filter'):
            return
        filter_func = self.filters.get(self.current_filter, self.apply_original)
        intensity = self.intensity_slider.get() / 100.0
        self.filtered_image = filter_func(intensity)
        self.show_image(self.filtered_image)

    def apply_original(self, intensity=1.0):
        return self.image.copy()

    def apply_sketch(self, intensity=1.0):
        gray = cv2.cvtColor(self.image, cv2.COLOR_RGB2GRAY)
        inv = 255 - gray
        blur = cv2.GaussianBlur(inv, (21, 21), 0)
        sketch = cv2.divide(gray, 255 - blur, scale=256)
        sketch_rgb = cv2.cvtColor(sketch, cv2.COLOR_GRAY2RGB)
        # Blend original and sketch based on intensity
        return cv2.addWeighted(self.image, 1 - intensity, sketch_rgb, intensity, 0)

    def apply_cinema(self):
        img = self.image.copy()
        # Apply a warm color filter
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        increase_lookup = np.array([min(i + 40, 255) for i in range(256)]).astype("uint8")
        img[:, :, 2] = cv2.LUT(img[:, :, 2], increase_lookup)  # Increase red channel
        img[:, :, 1] = cv2.LUT(img[:, :, 1], increase_lookup // 2)  # Slightly increase green channel
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        return img

    def apply_vintage(self, intensity=1.0):
        img = self.image.copy()
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        # A vintage effect by reducing saturation and adding a warm tone
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] *= (1 - 0.5 * intensity)  # reduce saturation
        hsv[:, :, 0] += 10 * intensity  # shift hue slightly
        hsv = np.clip(hsv, 0, 255).astype(np.uint8)
        img = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        return img

    def apply_sepia(self, intensity=1.0):
        img = self.image.copy()
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        kernel = np.array([[0.272, 0.534, 0.131],
                           [0.349, 0.686, 0.168],
                           [0.393, 0.769, 0.189]])
        sepia_img = cv2.transform(img, kernel)
        sepia_img = np.clip(sepia_img, 0, 255).astype(np.uint8)
        sepia_img = cv2.cvtColor(sepia_img, cv2.COLOR_BGR2RGB)
        # Blend original and sepia based on intensity
        return cv2.addWeighted(self.image, 1 - intensity, sepia_img, intensity, 0)

    def apply_pencil(self):
        gray = cv2.cvtColor(self.image, cv2.COLOR_RGB2GRAY)
        inv = 255 - gray
        blur = cv2.GaussianBlur(inv, (15, 15), 0)
        pencil = cv2.divide(gray, 255 - blur, scale=256)
        return cv2.cvtColor(pencil, cv2.COLOR_GRAY2RGB)

    def apply_negative(self, intensity=1.0):
        negative_img = 255 - self.image
        # Blend original and negative based on intensity
        return cv2.addWeighted(self.image, 1 - intensity, negative_img, intensity, 0)

    def apply_blur(self, intensity=1.0):
        img = self.image.copy()
        blurred = cv2.GaussianBlur(img, (15, 15), 0)
        # Blend original and blurred based on intensity
        return cv2.addWeighted(self.image, 1 - intensity, blurred, intensity, 0)

if __name__ == "__main__":
    root = Tk()
    app = PhotoFilterApp(root)
    root.mainloop()
