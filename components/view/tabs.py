import logging
import time

from components.view.bluetooth_tab import BluetoothTab
from components.view.radio_tab import RadioTab
from components.view.settings_tab import SettingsTab
from components.view.soundboard_tab import SoundboardTab
from components.view.taskbar import Taskbar
from core.factories.helper_factories import (
    create_bluetooth_helper,
    create_player_helper,
    create_theme_helper,
)
from core.factories.settings_factories import create_party_mode_settings
from helper.constants import Constants
from helper.page_state import PageState

logger = logging.getLogger(__name__)


class Tabs:
    taskbar: Taskbar = None
    radio_tab: RadioTab = None
    bluetooth_tab: BluetoothTab = None
    settings_tab: SettingsTab = None

    def __init__(
        self,
        taskbar: Taskbar,
        radio_tab: RadioTab,
        bluetooth_tab: BluetoothTab,
        soundboard_tab: SoundboardTab,
        settings_tab: SettingsTab,
    ):
        self.theme_helper = create_theme_helper()
        self.party_mode_settings = create_party_mode_settings()
        self.bluetooth_helper = create_bluetooth_helper()

        self.taskbar = taskbar
        self.radio_tab = radio_tab
        self.bluetooth_tab = bluetooth_tab
        self.soundboard_tab = soundboard_tab
        self.settings_tab = settings_tab

        self.player = create_player_helper()

    def change_tab(self, e):
        try:
            page = getattr(e, "page", None)
            if page is None:
                page = getattr(e.control, "page", None)
            if page is None:
                page = PageState.page

            if page is not None:
                page.theme_mode = self.theme_helper.get_theme()
                page.update()

            new_tab_index = e.control.selected_index

            try:
                self.radio_tab.get_song_info().reset()
            except Exception:
                logger.exception(
                    "Radio-Tab konnte beim Tabwechsel "
                    "nicht zurückgesetzt werden"
                )

            for tab in (
                self.radio_tab,
                self.bluetooth_tab,
                self.settings_tab,
                self.soundboard_tab,
            ):
                try:
                    tab.hide()
                except Exception:
                    logger.exception(
                        "Tab konnte beim Wechsel nicht ausgeblendet werden"
                    )

            if new_tab_index == 0:
                self.switch_radio_tab()
            elif new_tab_index == 1:
                self.switch_bluetooth_tab()
            elif new_tab_index == 2:
                if self.party_mode_settings.is_party_mode():
                    self.switch_soundboard_tab()
                else:
                    self.switch_settings_tab()
            elif new_tab_index == 3:
                self.switch_settings_tab()
        except Exception:
            logger.exception("Tabwechsel fehlgeschlagen")

    def switch_radio_tab(self):
        if self.bluetooth_helper.is_discovery_on():
            self.bluetooth_tab.get_btn_toggle().toggle_bluetooth_discovery()

        self.bluetooth_helper.disconnect()
        time.sleep(0.2)
        self.bluetooth_helper.turn_off()

        self.radio_tab.show()
        self.radio_tab.update()
        self.taskbar.update()

    def switch_bluetooth_tab(self):
        Constants.current_radio_station = {}

        try:
            self.player.pause()
        except Exception:
            logger.exception(
                "Radio konnte beim Wechsel zum Bluetooth-Tab "
                "nicht pausiert werden"
            )

        try:
            self.bluetooth_helper.turn_on()
        except Exception:
            logger.exception("Bluetooth konnte nicht eingeschaltet werden")

        try:
            self.taskbar.update()
        except Exception:
            logger.exception(
                "Taskbar konnte beim Bluetooth-Wechsel "
                "nicht aktualisiert werden"
            )

        self.bluetooth_tab.show()

        try:
            self.radio_tab.get_grid().disable_indicator()
            self.radio_tab.get_song_info().reset()
        except Exception:
            logger.exception(
                "Radioanzeige konnte beim Bluetooth-Wechsel "
                "nicht zurückgesetzt werden"
            )

    def switch_soundboard_tab(self):
        self.soundboard_tab.show()

    def switch_settings_tab(self):
        try:
            self.settings_tab.show()
        except Exception:
            logger.exception("Einstellungs-Tab konnte nicht geöffnet werden")
