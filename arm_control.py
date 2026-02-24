from adafruit_servokit import ServoKit
import tkinter as tk

# Initialize ServoKit
kit = ServoKit(channels=16)

# Servo channels
BASE = 8
ARM_FB = 12
ARM_UD = 15
GRIPPER = 7

# Initial angles
angles = {
    BASE: 180,
    ARM_FB: 90,
    ARM_UD: 90,
    GRIPPER: 90
}

STEP = 1
DELAY = 10   # milliseconds
moving = False

# Set initial positions
for ch in angles:
    kit.servo[ch].angle = angles[ch]

def start_move(channel, direction):
    global moving
    moving = True

    def move():
        if not moving:
            return

        angles[channel] += direction * STEP
        angles[channel] = max(0, min(180, angles[channel]))
        kit.servo[channel].angle = angles[channel]

        root.after(DELAY, move)

    move()

def stop_move(event=None):
    global moving
    moving = False

# GUI window
root = tk.Tk()
root.title("Robotic Arm - Mouse Control")
root.geometry("420x480")

tk.Label(root, text="Robotic Arm Controller",
         font=("Arial", 16)).pack(pady=10)

frame = tk.Frame(root)
frame.pack(pady=10)

def create_button(text, channel, direction, r, c):
    btn = tk.Button(frame, text=text, width=12, height=2)
    btn.grid(row=r, column=c, padx=8, pady=8)
    btn.bind("<ButtonPress-1>",
             lambda e: start_move(channel, direction))
    btn.bind("<ButtonRelease-1>", stop_move)

# Base
create_button("◀ Base Left", BASE, -1, 0, 0)
create_button("Base Right ▶", BASE, 1, 0, 2)

# Arm forward/back
create_button("▲ Forward", ARM_FB, 1, 1, 1)
create_button("▼ Backward", ARM_FB, -1, 3, 1)

# Arm up/down
create_button("Arm Up ▲", ARM_UD, 1, 1, 0)
create_button("Arm Down ▼", ARM_UD, -1, 1, 2)

# Gripper
create_button("Open Gripper", GRIPPER, 1, 2, 0)
create_button("Close Gripper", GRIPPER, -1, 2, 2)

tk.Button(root, text="Exit",
          width=15, height=2,
          command=root.destroy).pack(pady=20)

root.mainloop()