"""Isolated, optional keyboard bridge.

Streamlit has no native global keydown capture. Rather than build a full
bidirectional custom component, this injects a small invisible JS snippet
that listens for keydown on the parent document and synthesizes a real click
on the matching calculator button already rendered by Streamlit — reusing
the exact same on_click callback as a mouse click, with zero coupling to the
calculator engine or button-dispatch code.

If this module is skipped entirely, button clicks still fully drive the app.
"""

from __future__ import annotations

import streamlit.components.v1 as components

_KEY_TO_LABEL = {
    "0": "0", "1": "1", "2": "2", "3": "3", "4": "4",
    "5": "5", "6": "6", "7": "7", "8": "8", "9": "9",
    ".": ".", "+": "+", "-": "-", "*": "×", "/": "÷",
    "%": "%", "Enter": "=", "=": "=", "Backspace": "⌫", "Escape": "AC",
}


def inject_keyboard_bridge() -> None:
    """Render the invisible keydown-to-click bridge. Call once per page render."""
    key_map_js = ", ".join(f'"{key}": "{label}"' for key, label in _KEY_TO_LABEL.items())

    components.html(
        f"""
        <script>
        (function() {{
            const keyToLabel = {{{key_map_js}}};
            const doc = window.parent.document;
            if (doc.__calcKeyboardBound) return;
            doc.__calcKeyboardBound = true;

            doc.addEventListener('keydown', function(e) {{
                const label = keyToLabel[e.key];
                if (label === undefined) return;
                const buttons = doc.querySelectorAll('div[data-testid="stButton"] button');
                for (const btn of buttons) {{
                    if (btn.innerText.trim() === label) {{
                        e.preventDefault();
                        btn.click();
                        break;
                    }}
                }}
            }});
        }})();
        </script>
        """,
        height=0,
        width=0,
    )
