import flet as ft

from components.icon_btn import IconBtn
from core.factories.helper_factories import create_system_helper
from helper.responsive import responsive_width


class SettingsAppControlDialog(ft.AlertDialog):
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
                            text="App beenden",
                            icon=ft.Icons.LOGOUT,
                            on_click=self.system_helper.stop_app,
                        ),
                        IconBtn(
                            text="App neustarten",
                            icon=ft.Icons.REFRESH,
                            on_click=self.system_helper.restart_app,
                        ),
                    ],
                ),
            ],
        )

    def open_dialog(self):
        self.open = True
        self.update()
