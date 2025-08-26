import os
import subprocess
from PIL import Image
from skimage.transform import resize
import imageio

# --- CONFIGURATION ---
input_ani_dir = "input_ani"          # Folder with .ani files
output_frames_dir = "output_frames"  # Where frames and resized versions go
sizes = [16, 32, 48, 64, 128]        # Sizes to generate
pad_to_square = True                  # Auto-pad non-square frames

os.makedirs(output_frames_dir, exist_ok=True)

# --- FUNCTION TO PAD TO SQUARE ---
def pad_square(img: Image.Image) -> Image.Image:
    w, h = img.size
    if w == h:
        return img
    size = max(w, h)
    new_img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    new_img.paste(img, ((size - w)//2, (size - h)//2))
    return new_img

# --- STEP 1: Extract PNGs from .ani using win2xcur ---
for ani_file in os.listdir(input_ani_dir):
    if not ani_file.lower().endswith(".ani"):
        continue
    ani_path = os.path.join(input_ani_dir, ani_file)
    cursor_name = os.path.splitext(ani_file)[0]
    output_cursor_dir = os.path.join(output_frames_dir, cursor_name)
    os.makedirs(output_cursor_dir, exist_ok=True)

    print(f"Extracting {ani_file} -> {output_cursor_dir}")
    subprocess.run(["win2xcur", ani_path, "-o", output_cursor_dir], check=True)

# --- STEP 2: Process extracted PNGs ---
for cursor_name in os.listdir(output_frames_dir):
    cursor_dir = os.path.join(output_frames_dir, cursor_name)
    if not os.path.isdir(cursor_dir):
        continue

    for png_file in os.listdir(cursor_dir):
        if not png_file.lower().endswith(".png"):
            continue
        png_path = os.path.join(cursor_dir, png_file)
        img = Image.open(png_path)

        # Pad to square if needed
        if pad_to_square:
            img = pad_square(img)
            img.save(png_path)  # Overwrite original

        # Generate resized versions
        for size_out in sizes:
            if size_out == img.width:
                continue  # Already saved original size
            arr = imageio.imread(png_path)
            resized_arr = resize(arr, (size_out, size_out), anti_aliasing=True)
            resized_arr = (resized_arr * 255).astype('uint8')

            resized_dir = os.path.join(cursor_dir, f"{size_out}x{size_out}")
            os.makedirs(resized_dir, exist_ok=True)
            resized_path = os.path.join(resized_dir, png_file)
            imageio.imwrite(resized_path, resized_arr)

print("✅ All .ani files extracted, padded, and resized to multiple sizes.")
