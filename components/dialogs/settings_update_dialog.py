import flet as ft

from components.dialogs.download_dialog import DownloadDialog
from components.dialogs.error_dialog import ErrorDialog
from components.dialogs.success_dialog import SuccessDialog
from components.scrollbar import with_scrollbar_space
from core.factories.helper_factories import (
    create_revision_helper,
    create_settings_sync_helper,
    create_system_helper,
)
from helper.page_state import PageState
from helper.responsive import responsive_width


class SettingsUpdateDialog(ft.AlertDialog):
    branches_list = with_scrollbar_space(
        ft.ListView(visible=False, expand=True)
    )
    tags_list = with_scrollbar_space(ft.ListView(visible=False, expand=True))

    branches_loading_spinner = ft.ProgressRing()
    tags_loading_spinner = ft.ProgressRing()

    curr_revision_span = ft.TextSpan(
        "", style=ft.TextStyle(weight=ft.FontWeight.BOLD)
    )

    def __init__(self):
        super().__init__()
        self.system_helper = create_system_helper()
        self.settings_sync_helper = create_settings_sync_helper()
        self.revision_helper = create_revision_helper()

        self.download_dialog = DownloadDialog()
        self.error_dialog = ErrorDialog()
        self.success_dialog = SuccessDialog()

        PageState.page.add(self.download_dialog)
        PageState.page.add(self.error_dialog)
        PageState.page.add(self.success_dialog)

        self.title = ft.Text(
            spans=[
                ft.TextSpan("Aktueller Stand: "),
                self.curr_revision_span,
            ],
            max_lines=2,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
        self.content = ft.Column(
            width=responsive_width(500, margin=56),
            tight=True,
            controls=[
                ft.Divider(),
                ft.Tabs(
                    animation_duration=300,
                    tab_alignment=ft.TabAlignment.CENTER,
                    tabs=[
                        ft.Tab(
                            text="Branches",
                            content=ft.Column(
                                alignment=ft.MainAxisAlignment.CENTER,
                                horizontal_alignment=(
                                    ft.CrossAxisAlignment.CENTER
                                ),
                                controls=[
                                    self.branches_list,
                                    self.branches_loading_spinner,
                                ],
                            ),
                        ),
                        ft.Tab(
                            text="Versionen",
                            content=ft.Column(
                                alignment=ft.MainAxisAlignment.CENTER,
                                horizontal_alignment=(
                                    ft.CrossAxisAlignment.CENTER
                                ),
                                controls=[
                                    self.tags_list,
                                    self.tags_loading_spinner,
                                ],
                            ),
                        ),
                    ],
                    expand=True,
                ),
            ],
        )

    def open_dialog(self):
        self.open = True
        self.update()

        self.reload()

        self.fill_branches_list()
        self.fill_tags_list()
        self.curr_revision_span.text = self._get_current_revision()
        self.curr_revision_span.update()

        self.reload(show_spinner=False)

    def fill_branches_list(self):
        branches = self.revision_helper.get_branches()

        self.branches_list.controls.clear()
        self.branches_list.controls = self._get_items(branches)

    def fill_tags_list(self):
        tags = self.revision_helper.get_tags()

        self.tags_list.controls.clear()
        self.tags_list.controls = self._get_items(tags)

    def reload(self, show_spinner: bool = True):
        self.branches_loading_spinner.visible = show_spinner
        self.branches_loading_spinner.update()

        self.branches_list.visible = not show_spinner
        self.branches_list.update()

        self.tags_loading_spinner.visible = show_spinner
        self.tags_loading_spinner.update()

        self.tags_list.visible = not show_spinner
        self.tags_list.update()

    def _get_items(self, revisions: list[dict]):
        return [
            ft.TextButton(
                content=ft.Container(
                    content=ft.Row(
                        [
                            ft.Icon(
                                ft.Icons.DONE,
                                visible=(
                                    r["name"] == self._get_current_revision()
                                ),
                            ),
                            ft.Text(
                                r["name"],
                                size=18,
                                overflow=ft.TextOverflow.ELLIPSIS,
                                expand=True,
                            ),
                            ft.Text(
                                r["date"],
                                size=12,
                                width=80,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                        ],
                    ),
                ),
                on_click=lambda e, revision=r: self.on_revision_click(revision),
            )
            for r in revisions
        ]

    def on_revision_click(self, revision):
        self.download_dialog.open_dialog(revision)
        try:
            self.download_dialog.update_info(
                "Neue Version wird heruntergeladen..."
            )
            self.system_helper.change_revision(revision["name"])
            self.download_dialog.update_info("Dateien reparieren...")
            self.settings_sync_helper.validate_and_repair_all_settings()
            self.settings_sync_helper.validate_all_settings()
            self.success_dialog.open_dialog(
                "Updates",
                f'Updates für "{revision["name"]}" '
                f"erfolgreich heruntergeladen!",
                show_icon=True,
            )
        except Exception as e:
            self.error_dialog.open_dialog(e, show_icon=True)
        self.download_dialog.close_dialog()

    def _get_current_revision(self):
        return self.revision_helper.get_current_revision()
