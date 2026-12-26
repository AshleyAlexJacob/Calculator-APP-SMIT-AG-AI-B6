"""Light/dark color tokens and the single CSS injection point for the app."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ThemeColors:
    background: str
    display_text: str
    display_subtext: str
    digit_bg: str
    digit_bg_hover: str
    digit_text: str
    function_bg: str
    function_bg_hover: str
    function_text: str
    operator_bg: str
    operator_bg_hover: str
    operator_text: str
    border: str


LIGHT = ThemeColors(
    background="#F5F5F7",
    display_text="#1C1C1E",
    display_subtext="#8E8E93",
    digit_bg="#FFFFFF",
    digit_bg_hover="#ECECEE",
    digit_text="#1C1C1E",
    function_bg="#D6D6D8",
    function_bg_hover="#C8C8CA",
    function_text="#1C1C1E",
    operator_bg="#FF9F0A",
    operator_bg_hover="#FFB340",
    operator_text="#FFFFFF",
    border="#E2E2E4",
)

DARK = ThemeColors(
    background="#1C1C1E",
    display_text="#FFFFFF",
    display_subtext="#8E8E93",
    digit_bg="#333333",
    digit_bg_hover="#454545",
    digit_text="#FFFFFF",
    function_bg="#A5A5A5",
    function_bg_hover="#B8B8B8",
    function_text="#1C1C1E",
    operator_bg="#FF9F0A",
    operator_bg_hover="#FFB340",
    operator_text="#FFFFFF",
    border="#2C2C2E",
)


def get_theme(name: str) -> ThemeColors:
    return DARK if name == "dark" else LIGHT


def build_css(theme: ThemeColors, mode: str, history_open: bool = False) -> str:
    """Single <style> block parameterized by the active theme, mode width, and history panel state."""
    max_width = "640px" if mode == "scientific" else "360px"
    panel_width = "300px" if history_open else "0px"
    panel_padding = "1rem" if history_open else "0px"

    return f"""
<style>
.stApp {{
    background-color: {theme.background};
}}
header[data-testid="stHeader"] {{
    background-color: {theme.background};
}}
div.block-container {{
    max-width: {max_width};
    padding-top: 5rem;
    transition: max-width 0.2s ease;
}}
#calc-display {{
    text-align: right;
    font-family: -apple-system, "SF Pro Display", "Helvetica Neue", sans-serif;
    font-weight: 300;
    font-size: 3.2rem;
    color: {theme.display_text};
    padding: 1.2rem 0.5rem 0.6rem 0.5rem;
    overflow-x: auto;
    white-space: nowrap;
}}
#calc-subdisplay {{
    text-align: right;
    font-family: -apple-system, "SF Pro Display", "Helvetica Neue", sans-serif;
    font-size: 0.85rem;
    color: {theme.display_subtext};
    padding: 0 0.6rem;
}}
div[data-testid="stButton"] button {{
    width: 100%;
    aspect-ratio: 1 / 1;
    border-radius: 50%;
    border: none;
    font-size: 1.3rem;
    font-weight: 500;
    font-family: -apple-system, "SF Pro Display", "Helvetica Neue", sans-serif;
    background-color: {theme.digit_bg};
    color: {theme.digit_text};
    transition: background-color 0.1s ease;
}}
div[data-testid="stButton"] button:hover {{
    background-color: {theme.digit_bg_hover};
    color: {theme.digit_text};
    border: none;
}}
div[data-testid="stButton"] button:focus {{
    box-shadow: none;
    outline: none;
}}
div[data-testid*="olumn"] {{
    padding: 0.2rem;
}}
div[class*="st-key-btn-fn-"] button,
div[class*="st-key-btn-mem-"] button {{
    background-color: {theme.function_bg} !important;
    color: {theme.function_text} !important;
}}
div[class*="st-key-btn-fn-"] button:hover,
div[class*="st-key-btn-mem-"] button:hover {{
    background-color: {theme.function_bg_hover} !important;
}}
div[class*="st-key-btn-op-"] button,
div[class*="st-key-btn-eq-"] button {{
    background-color: {theme.operator_bg} !important;
    color: {theme.operator_text} !important;
}}
div[class*="st-key-btn-op-"] button:hover,
div[class*="st-key-btn-eq-"] button:hover {{
    background-color: {theme.operator_bg_hover} !important;
}}
hr {{
    border-color: {theme.border};
}}
div.stVerticalBlock[class*="st-key-history-panel"] {{
    position: fixed !important;
    top: 60px !important;
    left: 0 !important;
    height: calc(100vh - 60px) !important;
    width: {panel_width} !important;
    min-width: {panel_width} !important;
    max-width: {panel_width} !important;
    flex: none !important;
    padding: {panel_padding} !important;
    gap: 0.4rem !important;
    overflow-x: hidden !important;
    overflow-y: auto !important;
    background-color: {theme.background};
    border-right: 1px solid {theme.border};
    transition: width 0.2s ease, min-width 0.2s ease, max-width 0.2s ease, padding 0.2s ease;
    z-index: 1000;
    box-sizing: border-box !important;
}}
div[class*="st-key-history-panel"] div[data-testid="stElementContainer"] {{
    width: 100% !important;
}}
div[class*="st-key-history-panel"] div[data-testid="stButton"] {{
    width: 100% !important;
}}
div[class*="st-key-history-panel"] div[data-testid="stButton"] button {{
    width: 100% !important;
    aspect-ratio: unset;
    border-radius: 0.5rem;
    text-align: left;
    justify-content: flex-start;
    font-size: 0.85rem;
    font-weight: 400;
    padding: 0.5rem 0.6rem;
    background-color: transparent;
    color: {theme.display_text};
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
div[class*="st-key-history-panel"] div[data-testid="stButton"] button:hover {{
    background-color: {theme.digit_bg_hover};
}}
div[class*="st-key-history-panel"] [data-testid="stCaptionContainer"] {{
    color: {theme.display_subtext};
    padding: 0 0.6rem 0.6rem 0.6rem;
    margin-top: -0.4rem;
}}
div[class*="st-key-history-panel"] .hist-entry-name {{
    font-size: 0.78rem;
    font-weight: 600;
    color: {theme.display_text};
    padding: 0.25rem 0.6rem 0 0.6rem;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
div[class*="st-key-history-panel"] div[data-testid="stPopover"] button,
div[class*="st-key-history-panel"] div[class*="st-key-btn-hist-del-"] button {{
    width: 100% !important;
    aspect-ratio: unset !important;
    border-radius: 0.45rem !important;
    padding: 0.35rem 0.25rem !important;
    font-size: 0.85rem !important;
    text-align: center !important;
    justify-content: center !important;
    background-color: transparent !important;
    color: {theme.display_subtext} !important;
    border: none !important;
}}
div[class*="st-key-history-panel"] div[data-testid="stPopover"] button:hover {{
    background-color: {theme.digit_bg_hover} !important;
    color: {theme.display_text} !important;
}}
div[class*="st-key-history-panel"] div[class*="st-key-btn-hist-del-"] button:hover {{
    background-color: rgba(255, 69, 58, 0.16) !important;
    color: #FF453A !important;
}}
div[class*="st-key-btn-create-list"] button,
div[class*="st-key-btn-hist-save-"] button {{
    width: auto !important;
    aspect-ratio: unset !important;
    border-radius: 0.5rem !important;
    padding: 0.4rem 0.9rem !important;
    font-size: 0.85rem !important;
    background-color: {theme.operator_bg} !important;
    color: {theme.operator_text} !important;
}}
div[class*="st-key-btn-create-list"] button:hover,
div[class*="st-key-btn-hist-save-"] button:hover {{
    background-color: {theme.operator_bg_hover} !important;
}}
div[class*="st-key-btn-hist-toggle"] button {{
    position: fixed;
    top: 10px;
    left: 1rem;
    z-index: 999991;
    width: 2.4rem;
    height: 2.4rem;
    aspect-ratio: 1 / 1;
    border-radius: 50%;
    background-color: {theme.function_bg};
    color: {theme.function_text};
    font-size: 1.1rem;
}}
div[class*="st-key-btn-hist-toggle"] button:hover {{
    background-color: {theme.function_bg_hover};
}}
</style>
"""
