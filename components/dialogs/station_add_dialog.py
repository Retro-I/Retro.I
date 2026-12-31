import flet as ft

from components.dialogs.duplicate_dialog import DuplicateDialog
from components.radio_grid import RadioGrid
from core.factories.settings_factories import create_radio_stations_settings
from helper.constants import Constants
from helper.page_state import PageState
from helper.responsive import responsive_height, responsive_width

constants = Constants()


class StationAddDialog(ft.AlertDialog):
    station = {"name": ""}

    text = ft.Text(
        station["name"],
        max_lines=3,
        overflow=ft.TextOverflow.ELLIPSIS,
    )

    def __init__(self, radio_grid: RadioGrid):
        super().__init__()

        self.stations = create_radio_stations_settings()

        self.radio_grid = radio_grid
        self.duplicate_dialog = DuplicateDialog()

        PageState.page.add(self.duplicate_dialog)

        self.btn_play = ft.FilledButton(
            "Abspielen", on_click=lambda e: self.play(), disabled=False
        )
        self.btn_add = ft.FilledButton(
            "Zu Liste hinzufügen",
            on_click=lambda e: self.add_to_list(),
            disabled=False,
        )

        self.content = ft.Column(
            controls=[self.text],
            width=responsive_width(500, margin=56),
            tight=True,
            alignment=ft.MainAxisAlignment.CENTER,
        )
        self.title = ft.Text("Radiosender hinzufügen")
        self.actions = [
            self.btn_play,
            self.btn_add,
        ]
        self.actions_alignment = ft.MainAxisAlignment.SPACE_BETWEEN

        PageState.page.add(self)

    def play(self):
        self.close()
        self.radio_grid.change_radio_station(self.station)

    def add_to_list(self):
        self.btn_add.text = "Wird hinzugefügt..."
        self.btn_add.disabled = True
        self.btn_add.update()

        stations_list = self.stations.load_radio_stations()
        for el in stations_list:
            if el["name"] == self.station["name"]:
                self.duplicate_dialog.open_dialog(self.station["name"])
                return

        self.stations.add_station(self.station)
        self.radio_grid.reload()

        self.close()

    def close(self):
        self.open = False
        self.update()

    def open_dialog(self, element):
        self.station = element
        self.text.value = element["name"]
        self.open = True

        self.btn_add.disabled = False
        self.btn_add.text = "Zu Liste hinzufügen"
        self.btn_add.update()

        self.btn_play.disabled = False
        self.btn_play.update()

        self.update()

    def resize(self, width, height):
        super().resize(width, height)
        self.content.width = responsive_width(500, margin=56)
        self.content.height = responsive_height(500, margin=112)
        self.update()

    def on_route_change(self, route):
        if route == "/":
            self.close()
        else:
            self.open_dialog(route)
