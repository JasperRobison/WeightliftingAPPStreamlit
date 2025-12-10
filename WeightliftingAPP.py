import streamlit as st
import math

# --- CONFIGURATION (Kept from your original code) ---
AVAILABLE_PLATES = [
    # (Weight, Hex Color, Height Scale, Width Scale)
    (25.0, "#D9281E", 1.0, 1.3),   # Red (Large)
    (20.0, "#005BD5", 1.0, 1.1),   # Blue
    (15.0, "#F1C40F", 1.0, 1.0),   # Yellow
    (10.0, "#009F4D", 1.0, 0.9),   # Green
    (5.0,  "#FFFFFF", 0.6, 0.7),   # White (Tech)
    (2.5,  "#8B0902", 0.5, 0.5),   # Red (Small)
    (1.5,  "#DBB107", 0.45, 0.45), # Small Yellow
    (1.0,  "#025F2F", 0.40, 0.40), # Small Green
    (0.5,  "#FFFFFF", 0.35, 0.35), # Fractional
]

COLLAR_WEIGHT = 2.5
COLLAR_COLOR = "#95a5a6"
BAR_COLOR = "#7f8c8d"

st.set_page_config(page_title="Olympic Plate Loader", page_icon="🏋️")

# --- HELPER FUNCTIONS ---

def generate_barbell_svg(plates_list):
    """
    Draws the barbell using SVG (Scalable Vector Graphics) so it looks 
    crisp on any screen (phone or desktop).
    """
    canvas_width = 700
    canvas_height = 250
    center_y = canvas_height / 2
    
    # SVG Header
    svg_elements = [f'<svg width="100%" height="250" viewBox="0 0 {canvas_width} {canvas_height}" xmlns="http://www.w3.org/2000/svg">']
    
    # 1. Draw The Bar Sleeve
    start_x = 50
    sleeve_length = 350
    bar_thickness = 20
    
    # The Sleeve Rect
    svg_elements.append(
        f'<rect x="{start_x - 40}" y="{center_y - bar_thickness/2}" width="{sleeve_length + 40}" height="{bar_thickness}" fill="{BAR_COLOR}" stroke="black" />'
    )
    # The Inner Collar Stop
    svg_elements.append(
        f'<rect x="{start_x - 50}" y="{center_y - bar_thickness/1.5}" width="10" height="{bar_thickness * 1.33}" fill="{BAR_COLOR}" stroke="black" />'
    )

    # 2. Draw Plates
    current_x = start_x + 5
    base_height = 180
    base_width = 15
    
    for weight, color, h_scale, w_scale in plates_list:
        p_height = base_height * h_scale
        p_width = base_width * w_scale
        
        # Plate Rect
        svg_elements.append(
            f'<rect x="{current_x}" y="{center_y - p_height/2}" width="{p_width}" height="{p_height}" fill="{color}" stroke="black" stroke-width="1" />'
        )
        current_x += p_width

    # 3. Draw The Collar (Lock)
    collar_width = 20
    collar_height = 50
    svg_elements.append(
        f'<rect x="{current_x}" y="{center_y - collar_height/2}" width="{collar_width}" height="{collar_height}" fill="{COLLAR_COLOR}" stroke="black" stroke-width="2" />'
    )
    # The little handle on the collar
    svg_elements.append(
        f'<line x1="{current_x + 5}" y1="{center_y}" x2="{current_x + collar_width + 15}" y2="{center_y - 15}" stroke="black" stroke-width="4" />'
    )

    svg_elements.append('</svg>')
    return "".join(svg_elements)

# --- MAIN APP UI ---

st.title("🏋️ Olympic Plate Loader")

# Input Section
col1, col2 = st.columns(2)
with col1:
    target_weight = st.number_input("Target Weight (kg)", min_value=0.0, value=100.0, step=1.0)
with col2:
    bar_type_option = st.radio("Bar Type", ["Men's Bar (20kg)", "Women's Bar (15kg)"])
    bar_weight = 20.0 if "20kg" in bar_type_option else 15.0

# Calculation Logic
total_collar_weight = COLLAR_WEIGHT * 2
min_weight = bar_weight + total_collar_weight
weight_for_plates = target_weight - min_weight

plates_on_bar = []
final_msg = ""
is_error = False

# Logic Checks
if target_weight < min_weight:
    st.warning(f"Target is too low! Empty bar + collars = {min_weight}kg")
    is_error = True
else:
    weight_per_side = weight_for_plates / 2
    
    # Check for rounding
    remainder = weight_per_side % 0.5
    # Floating point math can be messy (e.g. 0.49999), so we check with a small epsilon
    if remainder > 0.001 and (0.5 - remainder) > 0.001:
        st.info("⚠️ Cannot load exact weight. Rounding down to nearest 0.5kg.")
        weight_per_side -= remainder

    remaining_weight = weight_per_side
    
    # Fill the bar
    for w_val, color, h_scale, w_scale in AVAILABLE_PLATES:
        count = int(round(remaining_weight, 2) // w_val)
        if count > 0:
            for _ in range(count):
                plates_on_bar.append((w_val, color, h_scale, w_scale))
            remaining_weight -= (count * w_val)

    # Calculate actual loaded total
    actual_side_weight = sum(p[0] for p in plates_on_bar)
    actual_total = bar_weight + total_collar_weight + (actual_side_weight * 2)

# --- DRAWING THE RESULTS ---

st.divider()

# Draw the barbell using HTML/SVG
svg_code = generate_barbell_svg(plates_on_bar)
st.markdown(svg_code, unsafe_allow_html=True)

# Summary Text
st.subheader("Load Summary (One Side)")

if is_error or not plates_on_bar:
    if not is_error:
        st.text("Bar is empty.")
else:
    # Group plates for text display (e.g., "3 x 20kg")
    counts = {}
    for p in plates_on_bar:
        w = p[0]
        counts[w] = counts.get(w, 0) + 1
    
    # Display text summary
    summary_cols = st.columns(len(counts))
    idx = 0
    
    # Sort keys high to low
    for w in sorted(counts.keys(), reverse=True):
        count = counts[w]
        # Find color name logic
        c_hex = next(c for wt, c, _, _ in AVAILABLE_PLATES if wt == w)
        
        with summary_cols[idx]:
            st.metric(label=f"{w} kg Plate", value=f"x {count}")
            # Show color swatch
            st.markdown(f'<div style="width:100%;height:10px;background-color:{c_hex};border-radius:2px;"></div>', unsafe_allow_html=True)
        idx = (idx + 1) % len(summary_cols)

    st.success(f"**Total Loaded:** {actual_total} kg")