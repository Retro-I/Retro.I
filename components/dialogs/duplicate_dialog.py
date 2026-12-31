import flet as ft

from helper.responsive import responsive_width


class DuplicateDialog(ft.AlertDialog):
    def __init__(self):
        super().__init__()

        self.title = ft.Text("Radiosender bereits vorhanden", max_lines=2)
        self.name_text = ft.Text(
            "",
            width=responsive_width(400, margin=56),
            max_lines=3,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
        self.content = self.name_text
        self.actions = [ft.FilledButton("Ok", on_click=lambda e: self.close())]
        self.actions_alignment = ft.MainAxisAlignment.END

    def open_dialog(self, name):
        self.name_text.value = f"{name} ist bereits in der Liste."
        self.name_text.update()
        self.open = True
        self.update()

    def close(self):
        self.open = False
        self.update()
