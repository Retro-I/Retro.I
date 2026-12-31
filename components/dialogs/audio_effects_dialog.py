import os

import flet as ft
from helper.responsive import is_mobile_width, responsive_width

from core.app_state import AppState
from core.factories.helper_factories import (
    create_audio_effects_helper,
    create_strip_state,
)
from core.factories.settings_factories import (
    create_bass_settings,
    create_treble_settings,
)
from helper.constants import Constants


class AudioEffectsDialog(ft.AlertDialog):
    def __init__(self):
        super().__init__()

        self.bass_steps = create_bass_settings()
        self.treble_steps = create_treble_settings()
        self.strip_state = create_strip_state()
        self.audio_effects = create_audio_effects_helper()
        self.is_mobile = (
            os.getenv("RETROI_WEB_MODE") == "1" and is_mobile_width()
        )

        self.bass_slider = ft.Slider(
            on_change=lambda e: self.on_bass_change(),
            min=self.bass_steps.get_min_step(),
            max=self.bass_steps.get_max_step(),
            divisions=self.bass_steps.get_steps_count() - 1,
            expand=True,
            value=Constants.current_bass_step,
        )

        self.treble_slider = ft.Slider(
            on_change=lambda e: self.on_treble_change(),
            min=self.treble_steps.get_min_step(),
            max=self.treble_steps.get_max_step(),
            divisions=self.treble_steps.get_steps_count() - 1,
            expand=True,
            value=Constants.current_treble_step,
        )

        self.bass_text = ft.Text(f"{Constants.current_bass_step}")
        self.treble_text = ft.Text(f"{Constants.current_treble_step}")
        self.bass_minus = ft.IconButton(
            icon=ft.Icons.REMOVE,
            tooltip="Bass verringern",
            on_click=lambda e: self.adjust_bass(-1),
            visible=self.is_mobile,
        )
        self.bass_plus = ft.IconButton(
            icon=ft.Icons.ADD,
            tooltip="Bass erhöhen",
            on_click=lambda e: self.adjust_bass(1),
            visible=self.is_mobile,
        )
        self.treble_minus = ft.IconButton(
            icon=ft.Icons.REMOVE,
            tooltip="Treble verringern",
            on_click=lambda e: self.adjust_treble(-1),
            visible=self.is_mobile,
        )
        self.treble_plus = ft.IconButton(
            icon=ft.Icons.ADD,
            tooltip="Treble erhöhen",
            on_click=lambda e: self.adjust_treble(1),
            visible=self.is_mobile,
        )

        self.title = ft.Text("Bässe/Treble")
        self.content = ft.Column(
            controls=[
                self._build_slider_row("Bässe", "bass"),
                self._build_slider_row("Treble", "treble"),
            ],
            width=responsive_width(500, margin=56),
            tight=True,
            spacing=12,
        )

    def _build_slider_row(self, label: str, control_name: str):
        value_text = getattr(self, f"{control_name}_text")
        slider = getattr(self, f"{control_name}_slider")
        if self.is_mobile:
            return ft.Column(
                tight=True,
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(label, expand=True),
                            value_text,
                            getattr(self, f"{control_name}_minus"),
                            getattr(self, f"{control_name}_plus"),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Row(controls=[slider], expand=True),
                ],
            )

        return ft.Row(
            controls=[ft.Text(label), value_text, slider],
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def update_content(self):
        self.bass_slider.value = Constants.current_bass_step
        self.bass_slider.divisions = self.bass_steps.get_steps_count() - 1
        self.bass_slider.update()
        self.bass_text.value = f"{Constants.current_bass_step}"
        self.bass_text.update()
        if self.is_mobile:
            self.bass_minus.disabled = (
                Constants.current_bass_step <= self.bass_steps.get_min_step()
            )
            self.bass_minus.update()
            self.bass_plus.disabled = (
                Constants.current_bass_step >= self.bass_steps.get_max_step()
            )
            self.bass_plus.update()

        self.treble_slider.value = Constants.current_treble_step
        self.treble_slider.divisions = self.treble_steps.get_steps_count() - 1
        self.treble_slider.update()
        self.treble_text.value = f"{Constants.current_treble_step}"
        self.treble_text.update()
        if self.is_mobile:
            self.treble_minus.disabled = (
                Constants.current_treble_step
                <= self.treble_steps.get_min_step()
            )
            self.treble_minus.update()
            self.treble_plus.disabled = (
                Constants.current_treble_step
                >= self.treble_steps.get_max_step()
            )
            self.treble_plus.update()

    def adjust_bass(self, direction: int):
        current_step = int(Constants.current_bass_step)
        value = max(
            self.bass_steps.get_min_step(),
            min(
                self.bass_steps.get_max_step(),
                current_step + direction,
            ),
        )
        if value == current_step:
            return
        self.bass_slider.value = value
        self.on_bass_change()

    def adjust_treble(self, direction: int):
        current_step = int(Constants.current_treble_step)
        value = max(
            self.treble_steps.get_min_step(),
            min(
                self.treble_steps.get_max_step(),
                current_step + direction,
            ),
        )
        if value == current_step:
            return
        self.treble_slider.value = value
        self.on_treble_change()

    def on_bass_change(self):
        Constants.current_bass_step = int(self.bass_slider.value or 0)
        self.audio_effects.update_bass(Constants.current_bass_step)
        self.update_content()

        self.strip_state.update_bass_strip(Constants.current_bass_step)
        AppState.app_state.update_taskbar()

    def on_treble_change(self):
        Constants.current_treble_step = int(self.treble_slider.value or 0)
        self.audio_effects.update_treble(Constants.current_treble_step)
        self.update_content()

        self.strip_state.update_treble_strip(Constants.current_treble_step)
        AppState.app_state.update_taskbar()

    def open_dialog(self):
        self.update_content()
        self.open = True
        self.update()
