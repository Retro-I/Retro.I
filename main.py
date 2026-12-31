import logging
import os
import threading

import flet as ft
from flet.app import app as flet_app

from components.dialogs.startup_error_dialog import StartupErrorDialog
from components.gpio_button import GpioButton
from components.rotary_bass import RotaryBass
from components.rotary_treble import RotaryTreble
from components.rotary_volume import RotaryVolume
from components.view.taskbar import Taskbar
from components.view.theme import Theme
from core.app_state import AppState
from core.factories.helper_factories import (
    create_audio_effects_helper,
    create_audio_helper,
    create_bluetooth_helper,
    create_logs_helper,
    create_player_helper,
    create_settings_sync_helper,
    create_sounds_helper,
    create_strip_state,
    create_system_helper,
    create_theme_helper,
    create_wifi_helper,
)
from core.factories.settings_factories import (
    create_gpio_settings,
    create_power_management_settings,
    create_radio_stations_settings,
    create_startup_error_settings,
)
from helper.constants import Constants
from helper.page_state import PageState

logger = logging.getLogger(__name__)

WEB_MODE = os.getenv("RETROI_WEB_MODE") == "1"
_runtime_lock = threading.Lock()
_runtime_started = False
_controls_started = False
_runtime_strip = None
_startup_sound_finished = threading.Event()

wifi_helper = create_wifi_helper()
bluetooth_helper = create_bluetooth_helper()
system_helper = create_system_helper()
startup_error_helper = create_startup_error_settings()
settings_sync_helper = create_settings_sync_helper()
stations_helper = create_radio_stations_settings()
constants = Constants()
sounds = create_sounds_helper()
audio_helper = create_audio_helper()
page_helper = PageState()
audio_effects = create_audio_effects_helper()
theme_helper = create_theme_helper()
gpio_helper = create_gpio_settings()
logs_helper = create_logs_helper()
player = create_player_helper()
power_management = create_power_management_settings()

app_state = AppState()


def on_error(e):
    startup_error_helper.write_startup_error(e)
    system_helper.change_revision("main")
    system_helper.restart_app()


def init():
    settings_sync_helper.validate_and_repair_all_settings()
    audio_helper.init_sound()
    logs_helper.print_debug_infos()


def initialize_runtime():
    global _runtime_started, _runtime_strip

    with _runtime_lock:
        if _runtime_started:
            return _runtime_strip

        try:
            init()
        except Exception as ex:
            logger.info(ex)

        bluetooth_helper.on_startup()
        _runtime_strip = create_strip_state()

        GpioButton(21, audio_helper.play_toast).activate()
        GpioButton(
            gpio_helper.shutdown_button(), system_helper.shutdown_system
        ).activate()
        _runtime_started = True

        return _runtime_strip


def start_controls_once():
    global _controls_started

    with _runtime_lock:
        if _controls_started:
            return

        def play_startup_sound():
            try:
                player.startup_sound()
                player.wait_for_playback(timeout=30)
            except Exception:
                logger.exception(
                    "Startup-Sound konnte nicht vollständig abgespielt werden"
                )
            finally:
                _startup_sound_finished.set()

        threading.Thread(target=play_startup_sound, daemon=True).start()
        audio_effects.start()
        RotaryVolume()
        RotaryBass()
        RotaryTreble()
        _controls_started = True


def _build_application(page: ft.Page, session):
    page.controls.clear()
    page.theme_mode = theme_helper.get_theme()
    page.spacing = 0
    page.title = "Retro.I"

    PageState.page = page
    strip = initialize_runtime()
    taskbar = Taskbar(
        on_bass_update=strip.update_bass_strip,
        on_treble_update=strip.update_treble_strip,
    )
    session["listener"] = taskbar.update
    app_state.subscribe(session["listener"])
    theme = Theme(taskbar, strip)

    page.navigation_bar = theme.navbar
    page.appbar = taskbar
    if not WEB_MODE:
        page.window.maximized = True
        page.window.frameless = True
    page.theme = theme.get()
    page.dark_theme = theme.get()

    for item in theme.get_tabs():
        page.add(item)

    theme.radio_tab.radio_grid.reload()

    if startup_error_helper.is_startup_error():
        startup_error_dialog = StartupErrorDialog()
        page.add(startup_error_dialog)
        # startup_error_dialog.open_dialog()

    page.update()

    start_controls_once()
    session["stop_event"] = threading.Event()

    def background_processes():
        while not session["stop_event"].is_set():
            try:
                theme.radio_tab.song_info_row.reload()
                taskbar.update()
                if power_management.shutdown_time_reached():
                    system_helper.shutdown_system()
            except Exception:
                logger.exception("Hintergrundaktualisierung fehlgeschlagen")
                break

            if session["stop_event"].wait(2):
                break

    process = threading.Thread(target=background_processes, daemon=True)
    session["thread"] = process
    process.start()

    favorite_station = stations_helper.get_favorite_station()
    if (
        audio_helper.is_default_station_autoplay_enabled()
        and favorite_station is not None
    ):
        favorite_index = stations_helper.load_radio_stations().index(
            favorite_station
        )

        def start_favorite_station_after_startup_sound():
            if not _startup_sound_finished.wait(timeout=30):
                logger.warning(
                    "Startup-Sound dauerte zu lange; "
                    "Favoritensender startet trotzdem"
                )
            theme.radio_tab.radio_grid.change_radio_station(
                station=favorite_station,
                index=favorite_index,
            )

        threading.Thread(
            target=start_favorite_station_after_startup_sound,
            daemon=True,
        ).start()


def main(page: ft.Page):
    session = {"released": False}

    def cleanup(event=None):
        if session["released"]:
            return
        session["released"] = True

        stop_event = session.get("stop_event")
        stop = getattr(stop_event, "set", None)
        if callable(stop):
            stop()
        process = session.get("thread")
        if process is not None and process is not threading.current_thread():
            process.join(timeout=3)

        listener = session.get("listener")
        if listener is not None:
            app_state.unsubscribe(listener)
        if PageState.page is page:
            PageState.page = None

    page.on_disconnect = None
    page.on_close = cleanup

    _build_application(page, session)


if WEB_MODE:
    flet_app(
        main,
        assets_dir="assets",
        view=ft.AppView.WEB_BROWSER,
        host=os.getenv("RETROI_WEB_HOST", "0.0.0.0"),
        port=int(os.getenv("RETROI_WEB_PORT", "8550")),
    )
else:
    flet_app(main, assets_dir="assets")
