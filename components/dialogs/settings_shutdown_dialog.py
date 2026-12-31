import flet as ft

from components.icon_btn import IconBtn
from core.factories.helper_factories import create_system_helper
from helper.responsive import responsive_width


class SettingsShutdownDialog(ft.AlertDialog):
    def __init__(self):
        super().__init__()

        self.system_helper = create_system_helper()

        self.content = ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            width=responsive_width(500),
            tight=True,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    wrap=True,
                    spacing=16,
                    run_spacing=16,
                    controls=[
                        IconBtn(
                            text="Herunterfahren",
                            icon=ft.Icons.POWER_SETTINGS_NEW,
                            on_click=self.system_helper.shutdown_system,
                        ),
                        IconBtn(
                            text="Neustarten",
                            icon=ft.Icons.RESTART_ALT,
                            on_click=self.system_helper.restart_system,
                        ),
                    ],
                ),
            ],
        )

    def open_dialog(self):
        self.open = True
        self.update()
