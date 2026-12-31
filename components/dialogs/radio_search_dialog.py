import asyncio

import flet as ft

from components.base_text_field import BaseTextField
from components.dialogs.station_add_dialog import StationAddDialog
from components.radio_grid import RadioGrid
from components.scrollbar import with_scrollbar_space
from core.factories.helper_factories import create_radio_meta_helper
from helper.responsive import responsive_height, responsive_width


class RadioSearchDialog(ft.AlertDialog):
    def __init__(self, radio_grid: RadioGrid):
        super().__init__()

        self.radio_meta_helper = create_radio_meta_helper()
        self.station_add_dialog = StationAddDialog(radio_grid)
        self.search_textfield = BaseTextField(label="Radiosender", expand=True)
        self.results = ft.Column(
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self.on_dismiss = lambda e: self.close()

        self.content = ft.Column(
            width=responsive_width(600),
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    controls=[
                        self.search_textfield,
                        ft.FilledButton(
                            "Suchen",
                            on_click=self.search_stations,
                        ),
                    ],
                    wrap=True,
                    spacing=8,
                    run_spacing=8,
                ),
                self.results,
            ],
        )

    def open_dialog(self):
        self.open = True
        self.update()

    def close(self):
        self.open = False
        self.update()

    async def search_stations(self, e=None):
        self.results.controls = [ft.ProgressRing()]
        self.results.update()

        name = (self.search_textfield.value or "").strip()
        try:
            stations = await asyncio.to_thread(
                self.radio_meta_helper.get_stations_by_name, name
            )
        except Exception:
            stations = []

        if not stations:
            self.results.controls = [ft.Text("Kein Radiosender gefunden!")]
            self.results.update()
            return

        station_controls = []
        for el in stations:
            img = ft.Container(
                ft.Icon(ft.Icons.MUSIC_NOTE), width=60, height=60
            )
            if el["logo"] != "":
                img = ft.Image(
                    el["logo"],
                    fit=ft.ImageFit.SCALE_DOWN,
                    border_radius=ft.border_radius.all(10),
                    width=50,
                    height=50,
                )

            element = ft.Container(
                content=ft.Row(
                    controls=[
                        img,
                        ft.Column(
                            expand=True,
                            controls=[
                                ft.Text(
                                    el["name"],
                                    weight=ft.FontWeight.BOLD,
                                    max_lines=2,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                ),
                                ft.Text(
                                    el["src"],
                                    max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                ),
                            ],
                        ),
                    ]
                ),
                on_click=lambda e, item=el: self.station_add_dialog.open_dialog(
                    item
                ),
            )

            station_controls.append(element)

        listview = with_scrollbar_space(
            ft.ListView(
                controls=station_controls,
                spacing=10,
                height=responsive_height(320, margin=112),
                width=responsive_width(600),
            )
        )
        self.results.controls = [listview]
        self.results.update()
