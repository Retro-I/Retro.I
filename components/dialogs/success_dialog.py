import flet as ft

from components.dialogs.updates_restart_dialog import UpdatesRestartDialog
from helper.page_state import PageState
from helper.responsive import responsive_height, responsive_width


class SuccessDialog(ft.AlertDialog):
    text = ft.Text("")
    display_icon = ft.Icon(ft.Icons.DOWNLOAD_DONE, size=36, visible=False)

    def __init__(self):
        super().__init__()
        self.updates_restart_dialog = UpdatesRestartDialog()

        PageState.page.add(self.updates_restart_dialog)

        self.title = ft.Text("", max_lines=2, overflow=ft.TextOverflow.ELLIPSIS)
        self.content = ft.Container(
            width=responsive_width(500, margin=56),
            height=responsive_height(320, margin=112),
            content=ft.Column(
                [self.display_icon, self.text],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                scroll=ft.ScrollMode.AUTO,
                tight=True,
            ),
        )
        self.modal = True
        self.actions = [
            ft.FilledButton(
                "Neustart",
                on_click=lambda e: self.updates_restart_dialog.open_dialog(),
            ),
        ]
        self.actions_alignment = ft.MainAxisAlignment.END

    def open_dialog(self, title: str, msg: str, show_icon: bool = False):
        self.title.value = title
        self.title.update()

        self.display_icon.visible = show_icon
        self.display_icon.update()

        self.text.value = msg
        self.text.update()
        self.open = True
        self.update()

    def close_dialog(self):
        self.open = False
        self.update()
