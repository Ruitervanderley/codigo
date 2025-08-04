import flet as ft

def main(page: ft.Page):
    page.title = "Teste de Animações Flet 0.70"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    
    # Testando AnimationValue
    print("AnimationValue disponível:", hasattr(ft, 'AnimationValue'))
    print("AnimationStyle disponível:", hasattr(ft, 'AnimationStyle'))
    
    # Container com animação tradicional (0.28.3 style)
    container_old = ft.Container(
        width=100,
        height=50,
        bgcolor=ft.Colors.BLUE,
        border_radius=10,
        animate=ft.Animation(300, ft.AnimationCurve.EASE_OUT)
    )
    
    # Testando se podemos usar AnimationValue
    try:
        # Tentativa de usar AnimationValue (nova funcionalidade)
        print("Tentando usar AnimationValue...")
        # animation_value = ft.AnimationValue(0, 100, ft.Animation(500, ft.AnimationCurve.LINEAR))
        # print("AnimationValue criado com sucesso!")
    except Exception as e:
        print(f"AnimationValue ainda não implementado: {e}")
    
    def animate_container(e):
        container_old.width = 200 if container_old.width == 100 else 100
        container_old.bgcolor = ft.Colors.RED if container_old.bgcolor == ft.Colors.BLUE else ft.Colors.BLUE
        container_old.update()
    
    page.add(
        ft.Text("Teste de Animações Flet 0.70.0.dev5276", size=20, weight="bold"),
        ft.Container(height=20),
        container_old,
        ft.Container(height=20),
        ft.ElevatedButton("Animar Container", on_click=animate_container),
        ft.Container(height=20),
        ft.Text("Versão: 0.70.0.dev5276")
    )

if __name__ == "__main__":
    ft.run(main) 