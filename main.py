import tkinter as tk
import hashlib
import random
from PIL import Image, ImageTk


def sha256(data):
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def get_crash_point(hash_str):
    h = int(hash_str[:13], 16)
    if h % 33 == 0:
        return 1.00
    crash_point = (100 * 100000 / (100000 - (h % 100000))) / 100
    return round(crash_point, 2)

def generate_seeds():
    return [
        sha256(str(random.random())),
        sha256(str(random.random())),
        sha256(str(random.random())),
        sha256(str(random.random()))
    ]


root = tk.Tk()
root.title("Fly with Me")
root.geometry("600x480")
root.resizable(False, False)

canvas = tk.Canvas(root, width=600, height=300, bg="skyblue")
canvas.pack()


use_image = True
try:
    airplane_img = Image.open("plane.png")
    airplane_img = airplane_img.resize((60, 40), Image.Resampling.LANCZOS)
    plane_tk = ImageTk.PhotoImage(airplane_img)
    plane = canvas.create_image(30, 150, anchor="center", image=plane_tk)
except Exception as e:
    print("Error loading image:", e)
    use_image = False
    plane = canvas.create_oval(20, 140, 60, 180, fill="gray")  # fallback shape


multiplier_label = tk.Label(root, text="Multiplier: 1.00x", font=("Helvetica", 16))
multiplier_label.pack(pady=5)

crash_label = tk.Label(root, text="", font=("Helvetica", 14))
crash_label.pack()

result_label = tk.Label(root, text="", font=("Helvetica", 14, "bold"))
result_label.pack(pady=5)

button_frame = tk.Frame(root)
button_frame.pack(pady=10)

simulate_button = tk.Button(button_frame, text="✈️ Launch Plane", font=("Helvetica", 14))
simulate_button.grid(row=0, column=0, padx=10)

cashout_button = tk.Button(button_frame, text="💸 Cash Out", font=("Helvetica", 14), state="disabled")
cashout_button.grid(row=0, column=1, padx=10)

tk.Label(root, text="", height=2).pack()

# === Game Variables ===
multiplier = 1.00
crash_point = 2.00
cashed_out = False
animation_running = False

# === Game Logic ===
def simulate_round():
    global multiplier, crash_point, cashed_out, animation_running

    if use_image:
        canvas.coords(plane, 30, 150)
    else:
        canvas.coords(plane, 20, 140, 60, 180)

    multiplier = 1.00
    cashed_out = False
    animation_running = True
    result_label.config(text="")
    crash_label.config(text="")
    cashout_button.config(state="normal")
    simulate_button.config(state="disabled")

    seeds = generate_seeds()
    combined = ''.join(seeds)
    hash_result = sha256(combined)
    crash_point = get_crash_point(hash_result)

    x = 0
    speed = 3

    def crash_fall():
        steps = 20
        def fall_step(i=0):
            if i >= steps:
                return
            canvas.move(plane, 3, 8)  # Fall diagonally down
            root.after(50, lambda: fall_step(i + 1))
        fall_step()

    def update_frame():
        nonlocal x
        global multiplier, cashed_out, animation_running

        if cashed_out or not animation_running:
            return

        if round(multiplier, 2) >= crash_point:
            crash_label.config(text=f"💥 Crashed at {round(multiplier, 2)}x", fg="red")
            result_label.config(text="❌ You didn't cash out in time!", fg="red")
            animation_running = False
            cashout_button.config(state="disabled")
            simulate_button.config(state="normal")
            crash_fall()
            return

        # Continue flying
        x += speed
        canvas.move(plane, speed, -0.5)
        multiplier += 0.05
        multiplier_label.config(text=f"Multiplier: {round(multiplier, 2)}x")

        root.after(50, update_frame)

    update_frame()

def cash_out():
    global cashed_out, multiplier, animation_running
    if animation_running:
        cashed_out = True
        result_label.config(text=f"✅ You cashed out at {round(multiplier, 2)}x!", fg="green")
        crash_label.config(text="")
        cashout_button.config(state="disabled")
        simulate_button.config(state="normal")
        animation_running = False

simulate_button.config(command=simulate_round)
cashout_button.config(command=cash_out)

root.mainloop()
