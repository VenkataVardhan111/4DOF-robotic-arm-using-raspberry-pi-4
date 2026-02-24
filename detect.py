from picamera2 import Picamera2
import cv2
import tkinter as tk
from PIL import Image, ImageTk
from adafruit_servokit import ServoKit
from time import sleep
import threading
import numpy as np

# ---------------- SERVO SETUP ----------------
kit = ServoKit(channels=16)

DIRECTION = 8
FWD_BACK = 12
UP_DOWN = 15
GRIPPER = 7

current_angle = {
    DIRECTION: 90,
    FWD_BACK: 90,
    UP_DOWN: 90,
    GRIPPER: 90
}

for ch in current_angle:
    kit.servo[ch].angle = current_angle[ch]

def smooth_servo_move(channel, start, end, step=1, delay=0.01):
    if start < end:
        for angle in range(start, end + 1, step):
            kit.servo[channel].angle = angle
            sleep(delay)
    else:
        for angle in range(start, end - 1, -step):
            kit.servo[channel].angle = angle
            sleep(delay)
    current_angle[channel] = end

def move_servo(channel, target):
    threading.Thread(
        target=smooth_servo_move,
        args=(channel, current_angle[channel], target),
        daemon=True
    ).start()

# ---------------- CAMERA SETUP ----------------
picam2 = Picamera2()
picam2.configure(
    picam2.create_preview_configuration(
        main={"format": "BGR888", "size": (640, 480)}
    )
)
picam2.start()

detected_center = None

# ---------------- OBJECT DETECTION ----------------
def detect_object(frame):
    global detected_center

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # RED color range (adjust if needed)
    lower_red1 = np.array([0, 120, 70])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 120, 70])
    upper_red2 = np.array([180, 255, 255])

    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    mask = mask1 + mask2

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    detected_center = None

    if contours:
        c = max(contours, key=cv2.contourArea)
        if cv2.contourArea(c) > 1000:
            x, y, w, h = cv2.boundingRect(c)
            cx = x + w // 2
            cy = y + h // 2
            detected_center = (cx, cy)

            cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
            cv2.circle(frame, (cx,cy), 5, (255,0,0), -1)

    return frame

# ---------------- AUTO PICK SEQUENCE ----------------
def auto_pick():
    if detected_center is None:
        print("No object detected")
        return

    print("Auto pick started")

    # Align arm (basic logic)
    move_servo(DIRECTION, 90)
    sleep(1)

    # Move forward
    smooth_servo_move(FWD_BACK, current_angle[FWD_BACK], 60)

    # Move down
    smooth_servo_move(UP_DOWN, current_angle[UP_DOWN], 120)

    # Close gripper
    smooth_servo_move(GRIPPER, 90, 120)

    # Lift up
    smooth_servo_move(UP_DOWN, current_angle[UP_DOWN], 60)

    print("Object picked")

# ---------------- GUI ----------------
root = tk.Tk()
root.title("Object Detection + Auto Grip")

video_label = tk.Label(root)
video_label.pack()

def update_frame():
    frame = picam2.capture_array()
    frame = detect_object(frame)
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    img = Image.fromarray(frame)
    imgtk = ImageTk.PhotoImage(img)

    video_label.imgtk = imgtk
    video_label.configure(image=imgtk)

    root.after(20, update_frame)

tk.Button(root, text="AUTO PICK",
          bg="green", fg="white",
          width=20,
          command=lambda: threading.Thread(target=auto_pick, daemon=True).start()
          ).pack(pady=10)

def close_app():
    picam2.stop()
    root.destroy()

tk.Button(root, text="EXIT", bg="red", fg="white",
          width=20, command=close_app).pack()

update_frame()
root.mainloop()