import os
import numpy as np
from PIL import Image

INPUT_FILE = "icons.jpg"  # укажите имя вашего файла
OUTPUT_DIR = "split_icons"
COLS = 5                  # 5 столбцов
ROWS = 6                  # 6 строк
PADDING = 10              # отступ вокруг каждой иконки (в пикселях)
BG_TOLERANCE = 25         # допуск цвета фона
TRANSPARENT_BG = False    # True — сделать фон прозрачным

names = [
    "01_spiral_notebook", "02_strategy", "03_clipboard", "04_monstera", "05_pencil",
    "06_notebook", "07_pen", "08_swatch", "09_photo_strips", "10_shopping_bag",
    "11_browser", "12_keyboard", "13_headphones", "14_open_book", "15_microphone",
    "16_camera", "17_flower", "18_todo_list", "19_coffee_cup", "20_potted_plant",
    "21_chat_bubbles", "22_tablet", "23_smartphone", "24_paintbrush", "25_notepad_L",
    "26_share", "27_sprout", "28_mail_send", "29_calendar", "30_lightbulb"
]

def get_grid_bounds(projection, count):
    active = np.where(projection > 2)[0]
    start, end = (int(active[0]), int(active[-1]) + 1) if len(active) else (0, len(projection))
    step = (end - start) / count
    bounds = [start]

    for i in range(1, count):
        center = int(start + i * step)
        search_r = max(1, int(step * 0.25))
        lo = max(start, center - search_r)
        hi = min(end, center + search_r)

        # Ищем середину пустого промежутка между иконками
        window = projection[lo:hi]
        min_indices = np.where(window == window.min())[0]
        split_pos = lo + int(min_indices[len(min_indices) // 2])
        bounds.append(split_pos)

    bounds.append(end)
    return [(bounds[i], bounds[i + 1]) for i in range(count)]

os.makedirs(OUTPUT_DIR, exist_ok=True)
img = Image.open(INPUT_FILE).convert("RGBA")
arr = np.array(img)

# Определяем фон по верхнему левому углу
bg_color = arr[0, 0, :3].astype(np.int16)
diff = np.abs(arr[:, :, :3].astype(np.int16) - bg_color).max(axis=2)
mask = diff > BG_TOLERANCE

# Делим на 6 строк и 5 столбцов
row_bounds = get_grid_bounds(mask.sum(axis=1), ROWS)
col_bounds = get_grid_bounds(mask.sum(axis=0), COLS)

idx = 0
for r_start, r_end in row_bounds:
    for c_start, c_end in col_bounds:
        cell_mask = mask[r_start:r_end, c_start:c_end]
        ys, xs = np.where(cell_mask)

        if len(xs) > 0 and len(ys) > 0:
            top = max(0, r_start + int(ys.min()) - PADDING)
            bottom = min(arr.shape[0], r_start + int(ys.max()) + 1 + PADDING)
            left = max(0, c_start + int(xs.min()) - PADDING)
            right = min(arr.shape[1], c_start + int(xs.max()) + 1 + PADDING)
        else:
            top, bottom, left, right = r_start, r_end, c_start, c_end

        crop_arr = arr[top:bottom, left:right].copy()
        if TRANSPARENT_BG:
            crop_arr[~mask[top:bottom, left:right], 3] = 0

        out_name = names[idx] if idx < len(names) else f"icon_{idx + 1:02d}"
        Image.fromarray(crop_arr).save(os.path.join(OUTPUT_DIR, f"{out_name}.png"))
        idx += 1

print(f"Готово! Сохранено {idx} иконок ({COLS} столбцов x {ROWS} строк) в '{OUTPUT_DIR}'.")