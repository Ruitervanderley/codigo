import flet as ft
import threading
import time
from datetime import datetime, timezone, timedelta
from cronometro import Cronometro
from config import RUTA_START_SOUND, RUTA_END_SOUND, TEMA, RUTA_LOGO
from typing import Any

class CronometroControl:
    def __init__(self, page, usuario, on_voltar=None):
        self.page = page
        self.usuario = usuario
        self.on_voltar = on_voltar
        self.cronometro = Cronometro()

        # Flags de controle e variáveis extras para UX
        self.stop_data_timer = False
        self.stop_progress_timer = False
        self.pulsando = False  # Para animação de pulso
        self.minimal_mode = False  # Modo minimalista que oculta controles
        self.historico_tempos = []  # Guarda os últimos tempos configurados

        # Configuração inicial da janela, tema e dimensões
        self.page.window.full_screen = True
        self.page.theme = ft.Theme(font_family="Inter")
        self.theme = TEMA
        self.update_dimensions()
        self.apply_theme()

        # Handler de redimensionamento temporariamente desabilitado
        # self.page.on_resize = self.resize_handler

        # Configuração do cronômetro e elementos visuais
        self.cronometro.definir_duracao(5 * 60)
        self.tempo_configurado = 5
        self.som_fim_tocado = False

        # Visor do cronômetro como Card
        self.contador_tempo = ft.Text(
            value="05:00",
            size=self.contador_size,
            weight="bold",
            color=self.text_color,
            text_align=ft.TextAlign.CENTER,
            semantics_label="tempo_restante",
            animate_opacity=ft.Animation(300, ft.AnimationCurve.EASE_IN_OUT),
            animate_scale=ft.Animation(300, ft.AnimationCurve.EASE_IN_OUT)
        )

        self.tempo_configurado_texto = ft.Text(
            value=f"Tempo: {self.tempo_configurado} minutos",
            size=16,
            color=self.text_color,
            text_align=ft.TextAlign.CENTER
        )

        # Barra de progresso flat com animação
        # Barra de progresso elegante e personalizada
        self.barra_progresso_interna = ft.Container(
            width=0,
            height=16,
            border_radius=8,
            bgcolor=ft.Colors.GREEN_500,
            animate=ft.Animation(400, ft.AnimationCurve.EASE_OUT),
            shadow=ft.BoxShadow(
                blur_radius=10,
                color=ft.Colors.GREEN_400,
                offset=ft.Offset(0, 2)
            )
        )

        self.container_barra_progresso = ft.Container(
            content=ft.Column(
                controls=[
                    # Container da barra com design elegante
                    ft.Container(
                        content=self.barra_progresso_interna,
                        width=self.progress_bar_width,
                        height=16,
                        border_radius=8,
                        bgcolor=ft.Colors.with_opacity(0.1, ft.Colors.GREY_400),
                        border=ft.border.all(1, ft.Colors.GREY_300),
                        shadow=ft.BoxShadow(
                            blur_radius=15,
                            color=ft.Colors.BLACK12,
                            offset=ft.Offset(0, 3)
                        )
                    ),
                    # Texto de progresso elegante
                    ft.Container(
                        content=ft.Text(
                            "Progresso",
                            size=12,
                            color=ft.Colors.GREY_600,
                            weight="medium",
                            text_align=ft.TextAlign.CENTER
                        ),
                        margin=ft.margin.only(top=8),
                        alignment=ft.Alignment(0, 0)
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=0
            ),
            margin=ft.margin.only(top=20, bottom=10),
            alignment=ft.Alignment(0, 0)
        )

        self.data_hora_texto = ft.Text(
            value=self.obter_data_hora(),
            size=16,
            color=self.text_color,
            weight="bold",
            text_align=ft.TextAlign.CENTER
        )

        # Áudios - Temporariamente desabilitado na versão 0.70.0.dev5276
        # self.start_audio = ft.Audio(src=RUTA_START_SOUND)
        # self.end_audio = ft.Audio(src=RUTA_END_SOUND)
        # self.page.overlay.extend([self.start_audio, self.end_audio])

        # Atalhos de teclado
        self.page.on_keyboard_event = self.handle_key_event

        # Inicia o timer de data/hora
        self.start_data_timer()

    def build_header(self):
        """Header elegante com logo centralizada"""
        return ft.Container(
            content=ft.Column(
                controls=[
                    # Logo centralizada no topo
                    ft.Container(
                        content=ft.Image(
                            src=RUTA_LOGO,
                            width=80,
                            height=80,
                            fit="contain"
                        ),
                        alignment=ft.Alignment(0, 0),
                        margin=ft.margin.only(bottom=20)
                    ),
                    # Título elegante
                    ft.Text(
                        "Cronômetro Inteligente",
                        size=28,
                        weight="bold",
                        color=ft.Colors.BLUE_GREY_900,
                        text_align=ft.TextAlign.CENTER
                    ),
                    # Data/hora elegante
                    ft.Container(
                        content=self.data_hora_texto,
                        margin=ft.margin.only(top=8),
                        padding=ft.padding.symmetric(horizontal=16, vertical=8),
                        bgcolor=ft.Colors.BLUE_GREY_100,
                        border_radius=20,
                        alignment=ft.Alignment(0, 0)
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=0
            ),
            padding=ft.padding.only(top=20, bottom=30),
            alignment=ft.Alignment(0, 0)
        )

    # def resize_handler(self, event: Any):
    #     """Handler chamado quando a janela é redimensionada."""
    #     self.update_dimensions()
    #     self.page.clean()
    #     self.page.add(self.build())
    #     self.page.update()

    def update_dimensions(self):
        largura_janela = getattr(self.page.window, "width", self.page.width)
        altura_janela = getattr(self.page.window, "height", self.page.height)
        
        # Tamanhos responsivos com clamp
        self.logo_size = min(80, largura_janela * 0.15)
        self.contador_size = max(56, min(96, largura_janela * 0.075))  # clamp(56, largura * 0.075, 96)
        self.button_width = max(120, min(200, largura_janela * 0.15))  # Botões maiores
        self.button_height = max(40, min(60, largura_janela * 0.06))   # Altura maior
        self.button_spacing = max(10, largura_janela * 0.02)           # Mais espaçamento
        self.progress_bar_width = largura_janela * 0.8

    def apply_theme(self):
        if self.theme == "Escuro":
            self.primary_color = ft.Colors.BLUE_GREY_900
            self.secondary_color = ft.Colors.BLUE_GREY_50
            self.text_color = ft.Colors.WHITE
            self.button_color = ft.Colors.BLUE_GREY_700
            self.button_text_color = ft.Colors.WHITE
            self.timer_background_color = ft.Colors.BLACK
            self.progress_bar_color = ft.Colors.LIGHT_GREEN_700
        else:
            self.primary_color = ft.Colors.BLUE_GREY_50
            self.secondary_color = ft.Colors.WHITE
            self.text_color = ft.Colors.BLACK
            self.button_color = ft.Colors.BLUE_GREY_300
            self.button_text_color = ft.Colors.BLACK
            self.timer_background_color = ft.Colors.WHITE
            self.progress_bar_color = ft.Colors.GREEN_700

    def obter_data_hora(self):
        return datetime.now(timezone(timedelta(hours=-3))).strftime("%d/%m/%Y %H:%M:%S")

    def start_data_timer(self):
        def tick():
            try:
                if self.stop_data_timer:
                    return
                self.atualizar_data_hora()
                threading.Timer(1.0, tick).start()
            except Exception:
                # Para a thread se houver erro (ex: aplicação fechada)
                self.stop_data_timer = True
        tick()

    def atualizar_data_hora(self):
        try:
            self.data_hora_texto.value = self.obter_data_hora()
            self.data_hora_texto.update()
        except Exception:
            # Para a atualização se houver erro
            self.stop_data_timer = True

    def snack(self, msg):
        """Wrapper para SnackBar otimizado"""
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text(msg),
            open=True
        )
        self.page.update()

    def build(self):
        self.update_dimensions()
        self.apply_theme()
        self.page.title = "Cronômetro Inteligente"
        self.page.vertical_alignment = ft.MainAxisAlignment.CENTER
        self.page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        # Card do visor do cronômetro - Design elegante e moderno
        # --------------- 3. CARD DO TEMPORIZADOR --------------
        self.timer_card = ft.Container(
            content=ft.Column(
                controls=[
                    # Timer principal com design elegante
                    ft.Container(
                        content=self.contador_tempo,
                        padding=ft.padding.symmetric(horizontal=60, vertical=40),
                        bgcolor=ft.Colors.WHITE,
                        border_radius=25,
                        shadow=ft.BoxShadow(
                            blur_radius=30,
                            color=ft.Colors.BLACK12,
                            offset=ft.Offset(0, 10)
                        ),
                        alignment=ft.Alignment(0, 0)
                    ),
                    # Texto do tempo configurado
                    ft.Container(
                        content=self.tempo_configurado_texto,
                        margin=ft.margin.only(top=16),
                        padding=ft.padding.symmetric(horizontal=20, vertical=8),
                        bgcolor=ft.Colors.BLUE_GREY_100,
                        border_radius=15,
                        alignment=ft.Alignment(0, 0)
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=0
            ),
            width=min(self.progress_bar_width, 600),  # Card mais compacto
            alignment=ft.Alignment(0, 0)
        )

        # --------------- 1. BOTÕES PRINCIPAIS -----------------
        botoes_principais = self.build_button_rows()

        # --------------- 2. BOTÕES AUXILIARES -----------------
        botoes_aux = ft.Column(
            spacing=16,  # Aumentado para melhor espaçamento vertical
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(spacing=8, alignment=ft.MainAxisAlignment.CENTER, controls=[  # Mantido 8 para horizontal
                    self.create_button("Tempo", "⏱️", self.abrir_dialogo_tempo),
                    self.create_button("Tela Cheia", ft.Icons.FULLSCREEN, self.toggle_full_screen),
                ]),
                ft.Row(spacing=8, alignment=ft.MainAxisAlignment.CENTER, controls=[  # Mantido 8 para horizontal
                    self.create_button("Tema", ft.Icons.BRIGHTNESS_4, self.toggle_theme),
                    self.create_button("Voltar", ft.Icons.ARROW_BACK, self.voltar_menu),
                ]),
            ],
        )

        # Se estiver em modo minimalista, exibe somente os elementos essenciais
        if self.minimal_mode:
            controls = [
                self.timer_card,
                ft.Container(height=14),
                self.container_barra_progresso,
                ft.Container(height=20),
                # Botão para sair do modo minimalista
                self.create_button("Sair do Modo Minimalista", ft.Icons.CANCEL, self.toggle_minimal_mode, tooltip="Exibe todos os controles")
            ]
        else:
            # Layout completo com controles
            historico_dropdown = None
            if self.historico_tempos:
                historico_dropdown = ft.Dropdown(
                    label="Histórico de Tempos",
                    width=120,
                    options=[
                        ft.dropdown.Option(f"{t} minutos") for t in sorted(self.historico_tempos)
                    ],
                    on_change=lambda e: self.selecionar_tempo(e.control.value),
                    tooltip="Selecione um tempo previamente usado"
                )

            controls = [
                self.timer_card,
                ft.Container(height=16),          # reduzido de 20 para 16
                self.container_barra_progresso,
                ft.Container(height=16),          # reduzido de 24 para 16
                botoes_principais,
                ft.Container(height=12),
                botoes_aux,
                # Se houver histórico, exibe o dropdown
                historico_dropdown if historico_dropdown else ft.Container()
            ]

        body = ft.Column(
            controls=[
                self.build_header(),
                # Espaçamento para centralizar o cronômetro
                ft.Container(height=40),
                self.timer_card,
                # Barra de progresso logo abaixo do cronômetro
                self.container_barra_progresso,
                # Espaçamento antes dos botões
                ft.Container(height=30),
            ] + controls[2:],  # Remove timer_card e container_barra_progresso pois já foram adicionados
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=0  # Controle manual do espaçamento
        )

        return ft.Container(
            content=body,
            expand=True,
            padding=ft.padding.symmetric(horizontal=24, vertical=20),
            bgcolor=ft.Colors.BLUE_GREY_50,  # Fundo mais elegante
            alignment=ft.Alignment(0, 0)  # Centraliza todo o conteúdo
        )

    def build_button_rows(self):
        """Constrói as linhas de botões principais manualmente"""
        linha1 = ft.Row(
            spacing=8,  # Reduzido de 12 para 8
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                self.create_button("Iniciar", ft.Icons.PLAY_ARROW, self.iniciar),
                self.create_button("Pausar", ft.Icons.PAUSE, self.pausar),
            ],
        )

        linha2 = ft.Row(
            spacing=8,  # Reduzido de 12 para 8
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                self.create_button("Retomar", ft.Icons.PLAY_ARROW, self.retomar),
                self.create_button("Reiniciar", ft.Icons.RESTART_ALT, self.reiniciar),
            ],
        )

        return ft.Column(
            spacing=16,  # Aumentado para melhor espaçamento vertical
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[linha1, linha2],
        )

    def create_button(self, text, icon, on_click, tooltip=""):
        # Preparar o conteúdo do botão
        if isinstance(icon, str):  # caso do emoji "⏱️"
            content = ft.Row(
                [ft.Text(icon, size=16), ft.Text(text, size=14)],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=8
            )
        else:
            content = ft.Row(
                [ft.Icon(icon, size=16), ft.Text(text, size=14)],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=8
            )

        btn = ft.ElevatedButton(
            content=content,
            on_click=on_click,
            width=160,                    # Largura otimizada
            height=48,                    # Altura fixa elegante
            bgcolor=ft.Colors.WHITE,      # Fundo branco elegante
            color=ft.Colors.BLUE_GREY_800,  # Texto escuro
            tooltip=tooltip,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=24),
                padding=ft.padding.symmetric(horizontal=16, vertical=12),
                overlay_color=ft.Colors.with_opacity(.1, ft.Colors.BLUE_GREY_300),
                shadow=ft.BoxShadow(
                    blur_radius=20,
                    color=ft.Colors.BLACK12,
                    offset=ft.Offset(0, 4)
                ),
            ),
        )
        return ft.Container(
            content=btn,
            shadow=ft.BoxShadow(
                blur_radius=20, color=ft.Colors.BLACK12, offset=ft.Offset(2, 4)
            ),
            animate_scale=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
        )

    def animar_botao(self, container, hover):
        container.scale = 1.05 if hover else 1
        container.update()

    def abrir_dialogo_tempo(self, e):
        def definir_tempo(e):
            try:
                minutos = int(minutos_input.value)
                if minutos <= 0:
                    raise ValueError
                self.cronometro.definir_duracao(minutos * 60)
                self.contador_tempo.value = f"{minutos:02}:00"
                self.tempo_configurado = minutos
                self.tempo_configurado_texto.value = f"Tempo: {self.tempo_configurado} minutos"
                # Atualiza histórico (não repete valores)
                if minutos not in self.historico_tempos:
                    self.historico_tempos.append(minutos)
                dialog.open = False
                self.snack(f"Cronômetro configurado para {minutos} minutos")
            except ValueError:
                self.snack("Por favor, insira um valor válido de minutos.")

        minutos_input = ft.TextField(
            label="Minutos",
            value=str(self.tempo_configurado),
            width=100,
            height=50,
            text_align=ft.TextAlign.CENTER,
            keyboard_type="number"
        )

        dialog = ft.AlertDialog(
            title=ft.Text("Definir Tempo Manual"),
            content=minutos_input,
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.fechar_dialogo(e, dialog)),
                ft.TextButton("Definir", on_click=definir_tempo),
            ],
            actions_alignment=ft.MainAxisAlignment.END
        )
        self.page.dialog = dialog
        dialog.open = True
        self.page.update()

    def fechar_dialogo(self, e, dialog):
        dialog.open = False
        self.page.update()

    def selecionar_tempo(self, valor):
        # Quando o usuário seleciona um tempo do histórico
        try:
            minutos = int(valor.split()[0])
            self.cronometro.definir_duracao(minutos * 60)
            self.contador_tempo.value = f"{minutos:02}:00"
            self.tempo_configurado = minutos
            self.tempo_configurado_texto.value = f"Tempo: {self.tempo_configurado} minutos"
            self.snack(f"Cronômetro configurado para {minutos} minutos")
        except Exception as ex:
            self.snack(f"Erro ao selecionar tempo: {str(ex)}")

    def mostrar_atalhos(self, e):
        dialog = ft.AlertDialog(
            title=ft.Text("Atalhos de Teclado"),
            content=ft.Text(
                "Atalhos de Teclado:\n"
                "- Iniciar: Enter\n"
                "- Pausar: Espaço\n"
                "- Reiniciar: R\n"
                "- Retomar: C"
            ),
            actions=[ft.TextButton("Fechar", on_click=lambda e: self.fechar_dialogo(e, dialog))],
            actions_alignment=ft.MainAxisAlignment.END
        )
        self.page.dialog = dialog
        dialog.open = True
        self.page.update()

    def enviar_notificacao(self):
        self.snack("Tempo esgotado!")
        self.tocar_som_fim()

    def tocar_som_inicio(self):
        # Temporariamente desabilitado na versão 0.70.0.dev5276
        # self.start_audio.play()
        pass

    def tocar_som_fim(self):
        # Temporariamente desabilitado na versão 0.70.0.dev5276
        # self.end_audio.play()
        pass

    def start_progress_timer(self):
        def tick():
            try:
                if self.stop_progress_timer:
                    return
                self.atualizar_progresso()
                threading.Timer(0.05, tick).start()
            except Exception:
                # Para a thread se houver erro (ex: aplicação fechada)
                self.stop_progress_timer = True
        tick()

    def atualizar_progresso(self):
        try:
            restante = self.cronometro.tempo_restante()
            if restante <= 0:
                if not self.som_fim_tocado:
                    self.enviar_notificacao()
                    self.som_fim_tocado = True

                def reiniciar_apos_delay():
                    try:
                        self.reiniciar(None)
                    except Exception as ex:
                        self.snack(f"Erro no reinício: {str(ex)}")
                threading.Timer(5.0, reiniciar_apos_delay).start()
                self.stop_progress_timer = True
                return

            # Atualiza a largura da barra conforme o progresso
            total_width = self.progress_bar_width
            progresso = (self.cronometro.duracao - restante) / self.cronometro.duracao if self.cronometro.duracao > 0 else 0
            nova_largura = total_width * progresso
            self.barra_progresso_interna.width = nova_largura
            
            # Atualiza a cor da barra (verde → laranja → vermelho) com cores sólidas
            cores = [ft.Colors.GREEN_400, ft.Colors.ORANGE_400, ft.Colors.RED_400]
            idx = 0 if progresso < 0.5 else 1 if progresso < 0.8 else 2
            self.barra_progresso_interna.bgcolor = cores[idx]
            self.barra_progresso_interna.update()

            # Atualiza a exibição do tempo restante
            minutos, segundos = divmod(int(restante), 60)
            self.contador_tempo.value = f"{minutos:02}:{segundos:02}"
            self.contador_tempo.update()

            # Inicia ou para a animação de pulso conforme o tempo restante
            proporcao_restante = restante / self.cronometro.duracao if self.cronometro.duracao > 0 else 0
            if proporcao_restante <= 0.2 and not self.pulsando:
                self.iniciar_animacao_pulso()
            elif proporcao_restante > 0.2 and self.pulsando:
                self.parar_animacao_pulso()
        except Exception:
            # Para a atualização se houver erro
            self.stop_progress_timer = True

    def iniciar_animacao_pulso(self):
        """Inicia a animação de pulso para alertar que o tempo está acabando."""
        self.pulsando = True
        self._pulsar_contador()

    def _pulsar_contador(self):
        """Função recursiva para criar o efeito de pulso usando animações nativas."""
        if not self.pulsando:
            return
        
        # Primeira fase: diminuir opacidade e aumentar escala
        self.contador_tempo.opacity = 0.5
        self.contador_tempo.scale = 1.05
        self.contador_tempo.update()
        
        # Segunda fase: restaurar valores após 500ms
        def restaurar():
            if self.pulsando:
                self.contador_tempo.opacity = 1
                self.contador_tempo.scale = 1
                self.contador_tempo.update()
                # Continua o pulso
                threading.Timer(0.5, self._pulsar_contador).start()
        
        threading.Timer(0.5, restaurar).start()

    def parar_animacao_pulso(self):
        """Para a animação de pulso e restaura os valores padrão."""
        self.pulsando = False
        self.contador_tempo.opacity = 1
        self.contador_tempo.scale = 1
        self.contador_tempo.update()

    def reiniciar(self, e):
        try:
            self.cronometro.reiniciar()
            self.snack("Cronômetro reiniciado")
            self.contador_tempo.value = f"{int(self.tempo_configurado):02}:00"
            self.contador_tempo.color = self.text_color
            self.contador_tempo.update()

            self.barra_progresso_interna.width = 0
            self.barra_progresso_interna.bgcolor = ft.Colors.GREEN_400
            self.barra_progresso_interna.update()

            self.som_fim_tocado = False
            self.stop_progress_timer = True
            time.sleep(0.05)
            self.stop_progress_timer = False
            self.parar_animacao_pulso()  # Para a animação de pulso, se ativa
        except Exception as ex:
            self.snack(f"Erro ao reiniciar: {str(ex)}")

    def iniciar(self, e):
        try:
            if not self.cronometro.em_andamento:
                self.cronometro.reiniciar()
                self.cronometro.definir_duracao(self.tempo_configurado * 60)
            
            self.cronometro.iniciar()
            self.start_progress_timer()
            self.snack("Cronômetro iniciado!")
        except Exception as ex:
            self.snack(f"Erro ao iniciar: {str(ex)}")

    def pausar(self, e):
        try:
            self.cronometro.pausar()
            self.snack("Cronômetro pausado")
        except Exception as ex:
            self.snack(f"Erro ao pausar: {str(ex)}")

    def confirm_parar(self, e):
        """Exibe um pop-up de confirmação antes de parar o cronômetro."""
        dialog = ft.AlertDialog(
            title=ft.Text("Confirmação"),
            content=ft.Text("Deseja realmente parar o cronômetro?"),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.fechar_dialogo(e, dialog)),
                ft.TextButton("Confirmar", on_click=lambda e: self.parar(e))
            ],
            actions_alignment=ft.MainAxisAlignment.END
        )
        self.page.dialog = dialog
        dialog.open = True
        self.page.update()

    def parar(self, e):
        try:
            self.cronometro.parar()
            self.snack("Cronômetro parado")
            self.contador_tempo.value = f"{int(self.tempo_configurado):02}:00"
            self.contador_tempo.color = self.text_color
            self.contador_tempo.update()

            self.barra_progresso_interna.width = 0
            self.barra_progresso_interna.bgcolor = ft.Colors.GREEN_400
            self.barra_progresso_interna.update()

            self.som_fim_tocado = False
            self.stop_progress_timer = True
            self.parar_animacao_pulso()
        except Exception as ex:
            self.snack(f"Erro ao parar: {str(ex)}")

    def retomar(self, e):
        try:
            self.cronometro.iniciar()
            self.snack("Cronômetro retomado")
            self.stop_progress_timer = True
            time.sleep(0.05)
            self.stop_progress_timer = False
            self.start_progress_timer()
        except Exception as ex:
            self.snack(f"Erro ao retomar: {str(ex)}")

    def handle_key_event(self, e: Any):
        actions = {"enter": self.iniciar, " ": self.pausar, "r": self.reiniciar, "c": self.retomar}
        if e.key.lower() in actions:
            actions[e.key.lower()](e)

    def toggle_theme(self, e):
        self.theme = "Claro" if self.theme == "Escuro" else "Escuro"
        self.apply_theme()
        self.page.clean()
        self.page.add(self.build())
        self.page.update()

    def toggle_full_screen(self, e):
        self.page.window.full_screen = not self.page.window.full_screen
        self.page.update()

    def toggle_minimal_mode(self, e):
        """Alterna entre o modo completo e o modo minimalista."""
        self.minimal_mode = not self.minimal_mode
        self.page.clean()
        self.page.add(self.build())
        self.page.update()

    def parar_threads(self):
        """Para todas as threads em execução"""
        self.stop_data_timer = True
        self.stop_progress_timer = True

    def voltar_menu(self, e):
        # Para todas as threads antes de voltar
        self.parar_threads()
        if self.on_voltar:
            self.on_voltar()

    def voltar(self):
        # Para todas as threads antes de voltar
        self.parar_threads()
        if self.on_voltar:
            self.on_voltar()
