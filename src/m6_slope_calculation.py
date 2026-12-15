
# ============================================================
# Module 6 : Wavefront Slope Calculation
# ============================================================

def calculate_slopes(
        spot_shifts,
        pixel_pitch=5e-6,
        focal_length=10e-3):

    print("\n========== MODULE 6 ==========\n")

    if not spot_shifts:
        raise ValueError("No spot shifts received.")

    if pixel_pitch <= 0 or focal_length <= 0:
        raise ValueError("Invalid optical parameters.")

    slopes = []

    print("Total Spot Shifts :", len(spot_shifts))
    print("--------------------------------")

    for shift in spot_shifts:

        spot = shift["spot"]
        row = shift["row"]
        col = shift["col"]

        dx = shift["dx"]
        dy = shift["dy"]

        # Pixel displacement to physical displacement
        displacement_x = dx * pixel_pitch
        displacement_y = dy * pixel_pitch

        # Calculate angular slopes
        sx = displacement_x / focal_length
        sy = displacement_y / focal_length

        slopes.append({
            "spot": spot,
            "row": row,
            "col": col,
            "sx": sx,
            "sy": sy
        })

        print(
            f"Spot {spot:03d}"
            f" | Row={row}"
            f" | Col={col}"
            f" | sx={sx:.8e}"
            f" | sy={sy:.8e}"
        )

    print("--------------------------------")
    print("Slope Calculation Completed")
    print("Total Slopes :", len(slopes))
    print("--------------------------------")

    return slopes


# ============================================================
# TEST MODULE
# ============================================================

if __name__ == "__main__":

    spot_shifts = [
        {
            "spot": 1,
            "row": 0,
            "col": 0,
            "dx": 2,
            "dy": 1
        },
        {
            "spot": 2,
            "row": 0,
            "col": 1,
            "dx": 2,
            "dy": 0
        },
        {
            "spot": 3,
            "row": 0,
            "col": 2,
            "dx": -1,
            "dy": -1
        }
    ]

    slopes = calculate_slopes(spot_shifts)

    print("\nReturned Slopes:")
    for slope in slopes:
        print(slope)
