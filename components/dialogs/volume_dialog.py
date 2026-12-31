import os

import flet as ft

from core.app_state import AppState
from core.factories.helper_factories import (
    create_audio_helper,
    create_strip_state,
)
from helper.responsive import is_mobile_width, responsive_width


class VolumeDialog(ft.AlertDialog):
    def __init__(self):
        super().__init__()

        self.strip_state = create_strip_state()
        self.audio_state = create_audio_helper()

        max_volume = 100

        self.volume_slider = ft.Slider(
            on_change=lambda e: self.on_volume_change(),
            min=0,
            max=max_volume,
            divisions=max_volume // self.audio_state.get_volume_step(),
            value=self.audio_state.get_volume(),
            expand=True,
        )
        self.volume_text = ft.Text(f"{self.audio_state.get_volume()}%")
        self.is_mobile = (
            os.getenv("RETROI_WEB_MODE") == "1" and is_mobile_width()
        )
        self.volume_minus = ft.IconButton(
            icon=ft.Icons.REMOVE,
            tooltip="Leiser",
            on_click=lambda e: self.adjust_volume(-1),
            visible=self.is_mobile,
        )
        self.volume_plus = ft.IconButton(
            icon=ft.Icons.ADD,
            tooltip="Lauter",
            on_click=lambda e: self.adjust_volume(1),
            visible=self.is_mobile,
        )

        self.title = ft.Text("Lautstärke")
        self.content = ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            width=responsive_width(500, margin=56),
            tight=True,
            controls=[
                ft.Switch(
                    "Stummschalten",
                    label_style=ft.TextStyle(size=18),
                    on_change=lambda e: self.toggle_mute(),
                    value=self.audio_state.is_mute(),
                ),
                ft.Row(
                    [
                        self.volume_minus,
                        self.volume_slider,
                        self.volume_plus,
                        self.volume_text,
                    ],
                    spacing=2,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
        )

    def update_content(self):
        muted = self.audio_state.is_mute()
        volume = self.audio_state.get_volume()
        self.volume_slider.disabled = muted
        self.volume_slider.value = volume
        self.volume_slider.update()
        self.volume_text.value = f"{volume}%"
        self.volume_text.update()
        self.volume_minus.disabled = muted or volume <= 0
        self.volume_minus.update()
        self.volume_plus.disabled = muted or volume >= 100
        self.volume_plus.update()

    def toggle_mute(self):
        self.audio_state.toggle_mute()
        self.update_content()

        self.strip_state.toggle_mute(self.audio_state.is_mute())
        AppState.app_state.update_taskbar()

    def on_volume_change(self):
        self.audio_state.set_volume(int(self.volume_slider.value))
        self.update_content()

        self.strip_state.update_sound_strip(int(self.audio_state.get_volume()))
        AppState.app_state.update_taskbar()

    def adjust_volume(self, direction: int):
        step = max(1, int(self.audio_state.get_volume_step()))
        volume = self.audio_state.get_volume()
        new_volume = max(0, min(100, volume + direction * step))
        if new_volume == volume:
            return

        self.audio_state.set_volume(new_volume)
        self.update_content()
        self.strip_state.update_sound_strip(new_volume)
        AppState.app_state.update_taskbar()

    def open_dialog(self):
        self.open = True
        self.update()

    def resize(self, width, height):
        super().resize(width, height)
        self.content.width = max(0, min(500, width - 56))
        self.content.update()
