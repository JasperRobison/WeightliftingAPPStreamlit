import tkinter as tk
from tkinter import messagebox

# =================CONFIGURATION=================
# Format: (Weight KG, Hex Color, Relative Height Scale, Relative Thickness Scale)
AVAILABLE_PLATES = [
    # --- Bumper Plates (Large Diameter) ---
    (25.0, "#D9281E", 1.0, 1.3),   # Red (Large)
    (20.0, "#005BD5", 1.0, 1.1),   # Blue
    (15.0, "#F1C40F", 1.0, 1.0),   # Yellow
    (10.0, "#009F4D", 1.0, 0.9),   # Green
    
    # --- Tech/Change Plates (Smaller Diameters) ---
    (5.0,  "#FFFFFF", 0.8, 0.7),   # White
    (2.5,  "#8B0902", 0.6, 0.5),   # Red (Small)
    (1.5,  "#DBB107", 0.55, 0.45), # Small Light Yellow
    (1.0,  "#025F2F", 0.50, 0.40), # Small Light Green
    (0.5,  "#FFFFFF", 0.45, 0.35), # Very Small White (Fractional)
]

COLLAR_WEIGHT = 2.5
COLLAR_COLOR = "#95a5a6" # Gray
BAR_COLOR = "#7f8c8d"   # Darker Gray
CANVAS_BG = "#2c3e50"   # Dark blue-gray background
# ===============================================

class PlateCalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Olympic Plate Loader")
        self.root.geometry("700x550")
        self.root.configure(bg=CANVAS_BG)

        # --- Variables ---
        self.target_weight_var = tk.StringVar(value="100")
        self.bar_type_var = tk.IntVar(value=20) # Default to 20kg Men's bar

        # --- GUI Setup ---
        self._setup_ui()

    def _setup_ui(self):
        # 1. Input Frame
        input_frame = tk.Frame(self.root, bg=CANVAS_BG, pady=20)
        input_frame.pack(fill="x")

        tk.Label(input_frame, text="Target Weight (kg):", bg=CANVAS_BG, fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=10)
        
        weight_entry = tk.Entry(input_frame, textvariable=self.target_weight_var, font=("Arial", 14), width=8)
        weight_entry.pack(side=tk.LEFT, padx=10)

        tk.Radiobutton(input_frame, text="Men's Bar (20kg)", variable=self.bar_type_var, value=20, bg=CANVAS_BG, fg="white", selectcolor="#34495e", font=("Arial", 10)).pack(side=tk.LEFT, padx=10)
        tk.Radiobutton(input_frame, text="Women's Bar (15kg)", variable=self.bar_type_var, value=15, bg=CANVAS_BG, fg="white", selectcolor="#34495e", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        calc_btn = tk.Button(input_frame, text="Calculate", command=self.perform_calculation, bg="#27ae60", fg="white", font=("Arial", 12, "bold"), padx=10, pady=5)
        calc_btn.pack(side=tk.LEFT, padx=20)

        # 2. Canvas
        canvas_frame = tk.Frame(self.root, bg=CANVAS_BG, pady=10, padx=20)
        canvas_frame.pack(fill="both", expand=True)
        
        self.canvas = tk.Canvas(canvas_frame, bg=CANVAS_BG, height=250, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # 3. Summary Frame
        summary_frame = tk.Frame(self.root, bg="#34495e", pady=15)
        summary_frame.pack(fill="x")
        
        self.summary_label = tk.Label(summary_frame, text="Enter weight and click Calculate", bg="#34495e", fg="white", font=("Arial", 11), justify=tk.LEFT)
        self.summary_label.pack()


    def perform_calculation(self):
        try:
            target_weight = float(self.target_weight_var.get())
            bar_weight = self.bar_type_var.get()
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid numeric weight.")
            return

        total_collar_weight = COLLAR_WEIGHT * 2
        min_possible_weight = bar_weight + total_collar_weight

        if target_weight < min_possible_weight:
            messagebox.showwarning("Warning", f"Target weight is too low. Empty bar + collars = {min_possible_weight}kg.")
            self.draw_empty_bar()
            self.summary_label.config(text=f"Weight too low. Minimum is {min_possible_weight}kg")
            return

        # --- CALCULATION LOGIC ---
        weight_for_plates = target_weight - bar_weight - total_collar_weight
        weight_per_side = weight_for_plates / 2

        # Smallest plate is 0.5kg, so smallest total jump is 1.0kg
        # Check if divisible by 0.5
        if (weight_per_side % 0.5) > 0.001 and (0.5 - (weight_per_side % 0.5)) > 0.001:
             messagebox.showwarning("Warning", "Cannot load exact weight. Smallest plate is 0.5kg (1kg total jump).\nRounding down.")
             weight_per_side = weight_per_side - (weight_per_side % 0.5)
             
        loaded_plates_info = []
        remaining_weight = weight_per_side

        for weight_val, hex_color, h_scale, w_scale in AVAILABLE_PLATES:
            # Use rounding to avoid floating point errors (e.g., 2.499999)
            count_needed = int(round(remaining_weight, 2) // weight_val)
            if count_needed > 0:
                for _ in range(count_needed):
                    loaded_plates_info.append((weight_val, hex_color, h_scale, w_scale))
                remaining_weight -= (count_needed * weight_val)

        actual_total = bar_weight + total_collar_weight + ( (weight_per_side - remaining_weight) * 2)

        self.draw_results(loaded_plates_info)
        self.update_summary(loaded_plates_info, bar_weight, actual_total, target_weight)


    def draw_empty_bar(self):
        self.draw_results([])

    def draw_results(self, plates_list):
        self.canvas.delete("all")
        c_width = self.canvas.winfo_width()
        c_height = self.canvas.winfo_height()
        center_y = c_height / 2

        BAR_THICKNESS = 20
        SLEEVE_LENGTH = c_width * 0.5
        START_X = c_width * 0.05 

        # Draw Bar Sleeve
        self.canvas.create_rectangle(START_X - 50, center_y - BAR_THICKNESS/2, 
                                     START_X + SLEEVE_LENGTH + 20, center_y + BAR_THICKNESS/2,
                                     fill=BAR_COLOR, outline=BAR_COLOR)
        
        self.canvas.create_rectangle(START_X - 60, center_y - BAR_THICKNESS/1.5, 
                                     START_X - 50, center_y + BAR_THICKNESS/1.5,
                                     fill=BAR_COLOR, outline=BAR_COLOR)

        current_x_cursor = START_X + 5 
        BASE_PLATE_HEIGHT = 180 
        BASE_PLATE_WIDTH = 15 

        # Draw Plates
        for weight, color, h_scale, w_scale in plates_list:
            p_height = BASE_PLATE_HEIGHT * h_scale
            p_width = BASE_PLATE_WIDTH * w_scale
            
            # Use BLACK outline for everything to create separation
            outline_color = "#000000"

            self.canvas.create_rectangle(
                current_x_cursor, center_y - (p_height/2),
                current_x_cursor + p_width, center_y + (p_height/2),
                fill=color, outline=outline_color, width=1
            )
            current_x_cursor += p_width

        # Draw Collar
        COLLAR_WIDTH = 20
        COLLAR_HEIGHT = 50
        self.canvas.create_rectangle(
            current_x_cursor, center_y - (COLLAR_HEIGHT/2),
            current_x_cursor + COLLAR_WIDTH, center_y + (COLLAR_HEIGHT/2),
            fill=COLLAR_COLOR, outline="#000000", width=2
        )
        self.canvas.create_line(current_x_cursor + 5, center_y, current_x_cursor+COLLAR_WIDTH+15, center_y-15, fill="#000000", width=4)


    def update_summary(self, plates_list, bar_weight, actual_total, original_target):
        counts = {}
        for p_data in plates_list:
            w = p_data[0]
            counts[w] = counts.get(w, 0) + 1
        
        summary_text = f"Bar: {bar_weight}kg  |  Collars: 2.5kg (x2)\n\nLOAD PER SIDE:\n"
        
        if not counts:
             summary_text += "No plates needed."
        else:
            sorted_weights = sorted(counts.keys(), reverse=True)
            pl_texts = []
            for w in sorted_weights:
                color_name = next(color for weight, color, _, _ in AVAILABLE_PLATES if weight == w)
                c_map = {
                    "#D9281E": "Red", 
                    "#005BD5": "Blue", 
                    "#F1C40F": "Yellow", 
                    "#009F4D": "Green", 
                    "#FFFFFF": "White"
                }
                c_name = c_map.get(color_name, "Color")
                pl_texts.append(f"{counts[w]} x {w}kg ({c_name})")
            
            summary_text += ",  ".join(pl_texts)

        summary_text += f"\n\nTotal Loaded Weight: {actual_total} kg"
        if actual_total != original_target:
             summary_text += f" (Target: {original_target}kg)"

        self.summary_label.config(text=summary_text)


if __name__ == "__main__":
    root = tk.Tk()
    app = PlateCalculatorApp(root)
    root.update_idletasks() 
    app.draw_empty_bar()
    root.mainloop()