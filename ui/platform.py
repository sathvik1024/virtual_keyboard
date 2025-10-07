from .button import Button

# Platforms (2 rows if more than 3)
platforms = ["Google", "YouTube", "Instagram", "Twitter"]

platform_buttons = []
for i, name in enumerate(platforms):
    row = i // 3   # 3 per row
    col = i % 3
    x = 50 + col * 220
    y = 40 + row * 80
    platform_buttons.append(Button(x, y, 200, 60, name))

def draw_platform_buttons(img, selected_platform):
    for btn in platform_buttons:
        active = (btn.text == selected_platform)
        btn.draw(img, active=active)

def detect_platform_selection(index_finger, current_platform):
    for btn in platform_buttons:
        if btn.is_hover(*index_finger):
            return btn.text
    return current_platform
