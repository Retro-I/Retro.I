import flet as ft

from core.factories.settings_factories import create_startup_error_settings
from helper.responsive import responsive_height, responsive_width


class StartupErrorDialog(ft.AlertDialog):
    text = ft.Text("")

    def __init__(self):
        super().__init__()

        self.startup_error_settings = create_startup_error_settings()

        self.title = ft.Text("Fehler beim Herunterladen des letzten Updates")
        self.content = ft.Container(
            width=responsive_width(500, margin=56),
            height=responsive_height(320, margin=112),
            content=ft.Column([self.text], scroll=ft.ScrollMode.AUTO),
        )
        self.modal = True
        self.actions = [
            ft.FilledButton("Ok", on_click=lambda e: self.close_dialog())
        ]
        self.actions_alignment = ft.MainAxisAlignment.END

    def open_dialog(self):
        err = self.startup_error_settings.startup_error()
        self.text.value = err if err is not None else "Unbekannter Fehler"
        self.text.update()
        self.open = True
        self.update()

        self.startup_error_settings.reset_startup_error()

    def close_dialog(self):
        self.open = False
        self.update()
