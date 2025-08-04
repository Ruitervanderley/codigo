import flet as ft
from config import TEMA

def aplicar_tema(theme):
    """Aplica o tema baseado na configuração."""
    if theme == "Escuro":
        return {
            "background_color": ft.Colors.GREY_900,
            "primary_color": ft.Colors.BLUE_GREY_800,
            "secondary_color": ft.Colors.BLUE_GREY_700,
            "text_color": ft.Colors.WHITE,
            "button_color": ft.Colors.BLUE_700,
            "button_text_color": ft.Colors.WHITE,
            "timer_background_color": ft.Colors.GREY_800,
            "progress_bar_color": ft.Colors.BLUE_500,
            "progress_bar_color_good": ft.Colors.GREEN_700,
            "progress_bar_color_warning": ft.Colors.ORANGE_700,
            "progress_bar_color_danger": ft.Colors.RED_700,
            "border_color": ft.Colors.GREY_700,
            "shadow_color": ft.Colors.BLACK54,
            "overlay_color": ft.Colors.with_opacity(0.8, ft.Colors.GREY_900),
            "text_color_warning": ft.Colors.ORANGE_300,
            "text_color_danger": ft.Colors.RED_300,
            "gradient_colors": [ft.Colors.GREY_900, ft.Colors.GREY_800],
            "hover_color": ft.Colors.BLUE_400,
            "accent_color": ft.Colors.ORANGE_400,
            "error_color": ft.Colors.RED_500,
            "success_color": ft.Colors.GREEN_500,
            "disabled_color": ft.Colors.GREY_400,
        }
    else:  # Tema Claro
        return {
            "background_color": ft.Colors.WHITE,
            "primary_color": ft.Colors.BLUE_50,
            "secondary_color": ft.Colors.WHITE,
            "text_color": ft.Colors.GREY_900,
            "button_color": ft.Colors.BLUE_500,
            "button_text_color": ft.Colors.WHITE,
            "timer_background_color": ft.Colors.GREY_100,
            "progress_bar_color": ft.Colors.GREEN_600,
            "progress_bar_color_good": ft.Colors.GREEN_700,
            "progress_bar_color_warning": ft.Colors.ORANGE_700,
            "progress_bar_color_danger": ft.Colors.RED_700,
            "border_color": ft.Colors.GREY_300,
            "shadow_color": ft.Colors.BLACK12,
            "overlay_color": ft.Colors.with_opacity(0.5, ft.Colors.GREY_900),
            "text_color_warning": ft.Colors.ORANGE_300,
            "text_color_danger": ft.Colors.RED_300,
            "gradient_colors": [ft.Colors.BLUE_50, ft.Colors.WHITE],
            "hover_color": ft.Colors.BLUE_400,
            "accent_color": ft.Colors.ORANGE_400,
            "error_color": ft.Colors.RED_500,
            "success_color": ft.Colors.GREEN_500,
            "disabled_color": ft.Colors.GREY_400,
        }
