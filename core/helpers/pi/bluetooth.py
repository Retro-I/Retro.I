import asyncio
import os
import re
import subprocess
import threading

from core.helpers.base.bluetooth import BaseBluetoothHelper
from helper.page_state import PageState


class PiBluetoothHelper(BaseBluetoothHelper):
    discovery_on = False
    PAIRING_WINDOW_SECONDS = 180

    def __init__(self):
        self._agent_thread = None
        self._agent_loop = None
        self._agent_bus = None
        self._agent_manager = None
        self._agent_ready = threading.Event()
        self._agent_error = None
        self._pairing_timer = None

    def on_startup(self):
        self.bluetooth_discovery_off()
        self.turn_off()

    def is_discovery_on(self):
        return self.discovery_on

    def toggle_bluetooth_discovery(self):
        if self.discovery_on:
            self.bluetooth_discovery_off()
        else:
            self.bluetooth_discovery_on()

        PageState.page.update()
        return self.discovery_on

    def turn_on(self):
        os.system("rfkill unblock 0")

    def turn_off(self):
        self._stop_pairing_agent()
        subprocess.run(["rfkill", "block", "0"], stdout=subprocess.DEVNULL)

    def is_bluetooth_on(self):
        status = subprocess.run(
            ["hciconfig"], stdout=subprocess.PIPE
        ).stdout.decode("utf-8")
        return "RUNNING" in status

    def bluetooth_discovery_on(self):
        if os.getenv("RETROI_WEB_MODE") == "1":
            self._start_pairing_agent()
            try:
                for command in (
                    "pairable",
                    "discoverable-timeout",
                    "discoverable",
                ):
                    value = (
                        str(self.PAIRING_WINDOW_SECONDS)
                        if command.endswith("timeout")
                        else "on"
                    )
                    subprocess.run(
                        ["bluetoothctl", command, value],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.PIPE,
                        text=True,
                    )
            except Exception:
                for command in ("pairable", "discoverable"):
                    subprocess.run(
                        ["bluetoothctl", command, "off"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                self._stop_pairing_agent()
                raise

            self._pairing_timer = threading.Timer(
                self.PAIRING_WINDOW_SECONDS, self.bluetooth_discovery_off
            )
            self._pairing_timer.daemon = True
            self._pairing_timer.start()
            self.discovery_on = True
            return

        os.system("bluetoothctl discoverable on")
        self.discovery_on = True

    def bluetooth_discovery_off(self):
        timer = self._pairing_timer
        self._pairing_timer = None
        if timer is not None and timer is not threading.current_thread():
            timer.cancel()

        if os.getenv("RETROI_WEB_MODE") == "1":
            for command in ("pairable", "discoverable"):
                subprocess.run(
                    ["bluetoothctl", command, "off"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            self._stop_pairing_agent()
            self.discovery_on = False
            return

        os.system("bluetoothctl discoverable off")
        self.discovery_on = False

    def _start_pairing_agent(self):
        if self._agent_thread is not None and self._agent_thread.is_alive():
            return

        self._agent_ready.clear()
        self._agent_error = None
        self._agent_thread = threading.Thread(
            target=self._run_pairing_agent, daemon=True
        )
        self._agent_thread.start()
        if not self._agent_ready.wait(timeout=10):
            self._stop_pairing_agent()
            raise RuntimeError("Bluetooth-Pairing-Agent konnte nicht starten")
        if self._agent_error is not None:
            raise RuntimeError(
                f"Bluetooth-Pairing-Agent fehlgeschlagen: {self._agent_error}"
            )

    def _run_pairing_agent(self):
        from dbus_next import DBusError
        from dbus_next.service import ServiceInterface, method

        object_path = "/org/retroi/BluetoothAgent"

        class AutomaticPairingAgent(ServiceInterface):
            def __init__(self):
                super().__init__("org.bluez.Agent1")

            @method()
            def Release(self):
                return

            @method()
            def RequestConfirmation(
                self, device: "o", passkey: "u"  # noqa: F821
            ):
                return

            @method()
            def RequestAuthorization(self, device: "o"):  # noqa: F821
                return

            @method()
            def AuthorizeService(self, device: "o", uuid: "s"):  # noqa: F821
                audio_services = {
                    "0000110a-0000-1000-8000-00805f9b34fb",
                    "0000110b-0000-1000-8000-00805f9b34fb",
                    "0000110c-0000-1000-8000-00805f9b34fb",
                    "0000110e-0000-1000-8000-00805f9b34fb",
                    "0000110f-0000-1000-8000-00805f9b34fb",
                    "0000111e-0000-1000-8000-00805f9b34fb",
                    "0000111f-0000-1000-8000-00805f9b34fb",
                }
                if uuid.lower() not in audio_services:
                    raise DBusError(
                        "org.bluez.Error.Rejected",
                        "Nur Bluetooth-Audio-Profile werden freigegeben",
                    )

            @method()
            def DisplayPinCode(self, device: "o", pincode: "s"):  # noqa: F821
                return

            @method()
            def DisplayPasskey(
                self, device: "o", passkey: "u", entered: "q"  # noqa: F821
            ):
                return

            @method()
            def RequestPinCode(self, device: "o") -> "s":  # noqa: F821
                raise DBusError(
                    "org.bluez.Error.Rejected",
                    "PIN-Eingabe ist im Web-Pairing nicht verfügbar",
                )

            @method()
            def RequestPasskey(self, device: "o") -> "u":  # noqa: F821
                raise DBusError(
                    "org.bluez.Error.Rejected",
                    "Passkey-Eingabe ist im Web-Pairing nicht verfügbar",
                )

            @method()
            def Cancel(self):
                return

        loop = asyncio.new_event_loop()
        self._agent_loop = loop
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(
                self._register_agent(AutomaticPairingAgent(), object_path)
            )
            self._agent_ready.set()
            loop.run_forever()
        except Exception as error:
            self._agent_error = error
            self._agent_ready.set()
        finally:
            if self._agent_bus is not None:
                try:
                    loop.run_until_complete(self._unregister_agent(object_path))
                except Exception:
                    pass
            loop.close()
            self._agent_loop = None
            self._agent_bus = None
            self._agent_manager = None

    async def _register_agent(self, agent, object_path):
        from dbus_next.aio import MessageBus
        from dbus_next.constants import BusType

        self._agent_bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
        self._agent_bus.export(object_path, agent)
        introspection = await self._agent_bus.introspect(
            "org.bluez", "/org/bluez"
        )
        bluez = self._agent_bus.get_proxy_object(
            "org.bluez", "/org/bluez", introspection
        )
        self._agent_manager = bluez.get_interface("org.bluez.AgentManager1")
        await self._agent_manager.call_register_agent(
            object_path, "NoInputNoOutput"
        )
        await self._agent_manager.call_request_default_agent(object_path)

    async def _unregister_agent(self, object_path):
        if self._agent_manager is not None:
            await self._agent_manager.call_unregister_agent(object_path)
        if self._agent_bus is not None:
            self._agent_bus.unexport(object_path)
            self._agent_bus.disconnect()

    def _stop_pairing_agent(self):
        loop = self._agent_loop
        thread = self._agent_thread
        if loop is not None and loop.is_running():
            loop.call_soon_threadsafe(loop.stop)
        if (
            thread is not None
            and thread.is_alive()
            and thread is not threading.current_thread()
        ):
            thread.join(timeout=5)
        self._agent_thread = None

    def get_bluetooth_display_name(self) -> str:
        result = subprocess.run(
            'bluetoothctl show | grep "Alias:" | cut -d ":" -f2-',
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def change_bluetooth_display_name(self, name):
        self.turn_off()
        os.system(f'bluetoothctl system-alias "{name}"')
        self.turn_on()

    def connect(self, mac_address):
        subprocess.run(["bluetoothctl", "connect", mac_address])

    def disconnect(self, address=None):
        if address is None:
            address = self.get_connected_device_mac()

        subprocess.run(["bluetoothctl", "disconnect", address])

    def get_paired_devices(self) -> list:
        output = subprocess.check_output(
            ["bluetoothctl", "devices", "Paired"], text=True
        )

        # Each line typically looks like: "Device XX:XX:XX:XX:XX:XX Device_Name"
        devices = {}
        for line in output.splitlines():
            match = re.match(
                r"^\s*Device\s+([0-9A-Fa-f:]{17})(?:\s+(.*))?$", line
            )
            if match:
                mac_address, name = match.groups()
                devices[mac_address] = {
                    "name": (name or "").strip(),
                    "mac_address": mac_address,
                }

        return list(devices.values())

    def remove_device(self, address):
        subprocess.run(["bluetoothctl", "remove", address])

    def get_connected_device(self):
        return subprocess.run(
            ["bluetoothctl", "devices", "Connected"], stdout=subprocess.PIPE
        ).stdout.decode("utf-8")

    def get_connected_device_name(self):
        match = re.search(
            r"^Device\s+([0-9A-Fa-f:]{17})(?:\s+(.*))?$",
            self.get_connected_device().strip(),
            re.MULTILINE,
        )
        return match.group(2).strip() if match and match.group(2) else ""

    def is_connected(self):
        return self.get_connected_device_mac() != ""

    def get_connected_device_mac(self):
        match = re.search(
            r"^Device\s+([0-9A-Fa-f:]{17})(?:\s+.*)?$",
            self.get_connected_device().strip(),
            re.MULTILINE,
        )
        return match.group(1) if match else ""
