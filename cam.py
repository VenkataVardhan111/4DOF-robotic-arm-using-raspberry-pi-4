from picamera2 import Picamera2
import cv2
import tkinter as tk
from PIL import Image, ImageTk

# Initialize camera
picam2 = Picamera2()
picam2.configure(
    picam2.create_preview_configuration(
        main={"format": "BGR888", "size": (640, 480)}
    )
)
picam2.start()

# Create GUI window
root = tk.Tk()
root.title("Raspberry Pi Camera")

label = tk.Label(root)
label.pack()

def update_frame():
    frame = picam2.capture_array()

    # Convert BGR (OpenCV) to RGB (Tkinter)
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(frame)
    imgtk = ImageTk.PhotoImage(image=img)

    label.imgtk = imgtk
    label.configure(image=imgtk)

    root.after(10, update_frame)  # refresh rate

def close_app():
    picam2.stop()
    root.destroy()

button = tk.Button(root, text="Close", command=close_app)
button.pack(pady=10)

update_frame()
root.mainloop()
