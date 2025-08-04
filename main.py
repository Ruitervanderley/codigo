import flet as ft
from login import login_page

def main(page: ft.Page):
    """Função principal que inicia a aplicação e carrega a página de login."""
    page.title = "TempoCamara - Cronômetro Inteligente"
    page.window_width = 1200
    page.window_height = 800
    page.window_resizable = True
    login_page(page)  # Carrega a interface de login

if __name__ == "__main__":
    # Inicializa a aplicação Flet
    ft.run(main)
