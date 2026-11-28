"""Collect every translatable text of the Settings window (used by the i18n test)."""
import ast
import os

SETTINGS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "SettingsWindow.py")
_LABEL_HELPERS = {"_header": 1, "_note": 1, "_toggle_row": 1, "_dropdown_row": 1, "_entry_row": 1, "_hotkey_row": 1}
_PREFIX = "  └ "


def _const_str(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def collect_settings_strings(path=SETTINGS_PATH):
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    found = set()

    def add(text):
        if text:
            found.add(text[len(_PREFIX):] if text.startswith(_PREFIX) else text)

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            name = node.func.attr
            if name == "_t" and node.args:
                add(_const_str(node.args[0]))
            elif name in _LABEL_HELPERS and len(node.args) > _LABEL_HELPERS[name]:
                add(_const_str(node.args[_LABEL_HELPERS[name]]))
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            target = node.targets[0].id
            if target == "fps_note":
                add(_const_str(node.value))
            elif target == "nav_items" and isinstance(node.value, ast.List):
                for elt in node.value.elts:
                    add(_const_str(elt.elts[0]))
            elif target.startswith("PROFILE_MODE_"):
                add(_const_str(node.value))
            elif target == "VIEW_LABELS" and isinstance(node.value, ast.Dict):
                for value in node.value.values:
                    add(_const_str(value))
            elif target == "DROPDOWN_MAPS" and isinstance(node.value, ast.Dict):
                for key, mapping in zip(node.value.keys, node.value.values):
                    if _const_str(key) in ("oled_language",):
                        continue
                    for label in mapping.keys:
                        text = _const_str(label)
                        if _const_str(key) == "ui_language" and text != "Auto (Windows)":
                            continue
                        add(text)
    return found


if __name__ == "__main__":
    for text in sorted(collect_settings_strings()):
        print(repr(text))
