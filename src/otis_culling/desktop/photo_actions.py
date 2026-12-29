"""Shared colors and accessible controls for inspecting photographs."""
from PySide6.QtWidgets import QPushButton


def style_decision(button, keep):
    background, border, hover = (
        ("#17382B", "#82C7A2", "#24513F") if keep else ("#40242A", "#D98282", "#5B3039")
    )
    button.setStyleSheet(f"""
        QPushButton {{color:#F0F0F0; background:{background}; border:2px solid {border};
                     border-radius:8px; padding:4px 8px;}}
        QPushButton:hover {{background:{hover};}}
        QPushButton:pressed {{background:#1E1E1E;}}
        QPushButton:focus {{border-color:#3D8DCC;}}
        QPushButton:disabled {{background:#202126; border-color:#454850; color:#9FA5AF;}}
    """)


def label_choices(keep_button, reject_button, name, *, comparing=False, pair=False, shortcuts=False, inline_shortcuts=True):
    if pair:
        for button, label in ((keep_button, "Giữ cả 2"), (reject_button, "Bỏ cả 2")):
            title = f"{label} · {name}"
            button.setText(label)
            button.setAccessibleName(title)
            button.setToolTip(title)
        return
    for button, verb in ((keep_button, "Giữ"), (reject_button, "Bỏ")):
        label = f"{verb} ảnh bên trái" if comparing else verb
        title = f"{label} · {name}" if comparing else f"{verb} {name}"
        key = ("Space" if verb == "Giữ" else "Del") if shortcuts else ""
        hint = f"{title} · {key}" if key else title
        button.setText(f"{verb} · {key}" if key and inline_shortcuts else label)
        button.setAccessibleName(hint if inline_shortcuts else title)
        button.setToolTip(f"{hint} trong phiên lọc.")


def close_photo(callback):
    button = QPushButton("×")
    button.setAutoDefault(False)
    button.setFixedSize(32, 30)
    button.setAccessibleName("Đóng ảnh")
    button.setToolTip("Đóng ảnh (Esc)")
    style_decision(button, False)
    button.clicked.connect(callback)
    return button
