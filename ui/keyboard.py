from .button import Button

# ------------------ Keyboard Layout ------------------
keyboard = [
    list("Q W E R T Y U I O P".split()),
    list("A S D F G H J K L".split()),
    list("Z X C V B N M".split())
]

key_w, key_h = 40, 40   # medium size keys
start_x, start_y = 50, 200   # pushed further down
spacing = 15  # spacing between keys

def create_keyboard_buttons():
    buttons = []
    for i, row in enumerate(keyboard):
        for j, key in enumerate(row):
            buttons.append(Button(start_x + j * (key_w + spacing),
                                  start_y + i * (key_h + spacing),
                                  key_w, key_h, key))
    return buttons

# Special buttons
erase_button = Button(start_x + 9 * (key_w + spacing), start_y + 2 * (key_h + spacing), key_w + 50, key_h, "Erase")
submit_button = Button(50, start_y + 3 * (key_h + spacing) + 70, 180, 55, "Submit")

def draw_keyboard(img, buttons):
    for btn in buttons:
        btn.draw(img)
