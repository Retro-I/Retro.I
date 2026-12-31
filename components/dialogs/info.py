import flet as ft

from core.factories.helper_factories import (
    create_revision_helper,
    create_system_helper,
)


class Info(ft.ListView):
    version_text = ft.TextSpan("")
    cpu_temp_text = ft.TextSpan("")
    download_rate_text = ft.TextSpan("")
    ssid_text = ft.TextSpan("")
    ip_text = ft.TextSpan("")
    hostname_text = ft.TextSpan("")
    subnetmask_text = ft.TextSpan("")
    mac_text = ft.TextSpan("")
    gateway_text = ft.TextSpan("")
    dns_pri_text = ft.TextSpan("")
    dns_sec_text = ft.TextSpan("")

    @staticmethod
    def _info_text(spans):
        return ft.Text(
            spans=spans,
            size=16,
            max_lines=2,
            overflow=ft.TextOverflow.ELLIPSIS,
        )

    def __init__(self):
        super().__init__()

        self.system_helper = create_system_helper()
        self.revision_helper = create_revision_helper()

        self.expand = True
        self.controls = [
            ft.Text("System", weight=ft.FontWeight.BOLD, size=28),
            self._info_text([ft.TextSpan("Version: "), self.version_text]),
            self._info_text(
                [
                    ft.TextSpan("Datum: "),
                    ft.TextSpan(self.system_helper.get_curr_date()),
                ]
            ),
            self._info_text(
                [ft.TextSpan("CPU-Temperatur: "), self.cpu_temp_text]
            ),
            self._info_text(
                [
                    ft.TextSpan("Downloadrate: "),
                    self.download_rate_text,
                    ft.TextSpan(" kB/s"),
                ]
            ),
            ft.Divider(),
            ft.Text("IP-Config", weight=ft.FontWeight.BOLD, size=28),
            self._info_text([ft.TextSpan("SSID: "), self.ssid_text]),
            self._info_text([ft.TextSpan("IP-Adresse: "), self.ip_text]),
            self._info_text([ft.TextSpan("Hostname: "), self.hostname_text]),
            self._info_text(
                [ft.TextSpan("Subnetzmaske: "), self.subnetmask_text]
            ),
            self._info_text([ft.TextSpan("MAC-Adresse: "), self.mac_text]),
            self._info_text([ft.TextSpan("Gateway: "), self.gateway_text]),
            self._info_text([ft.TextSpan("DNS Primär: "), self.dns_pri_text]),
            self._info_text([ft.TextSpan("DNS Sekundär: "), self.dns_sec_text]),
        ]

    def set_system_info(self):
        self.version_text.text = self.revision_helper.get_current_revision()
        self.version_text.update()

        self.cpu_temp_text.text = self.system_helper.get_cpu_temp()
        self.cpu_temp_text.update()

        self.download_rate_text.text = round(
            self.system_helper.get_download_rate(), 2
        )
        self.download_rate_text.update()

        self.update_ip_config()

    def update_ip_config(self):
        ip_config = self.system_helper.get_network_config()

        self.ssid_text.text = ip_config["ssid"] or ""
        self.ip_text.text = ip_config["ip"] or ""
        self.hostname_text.text = ip_config["hostname"] or ""
        self.subnetmask_text.text = ip_config["subnetmask"] or ""
        self.mac_text.text = ip_config["mac_address"] or ""
        self.gateway_text.text = ip_config["gateway"] or ""
        self.dns_pri_text.text = ip_config["dns"][0] or ""
        try:
            self.dns_sec_text.text = ip_config["dns"][1] or ""
        except IndexError:
            self.dns_sec_text.text = ""

        self.ssid_text.update()
        self.ip_text.update()
        self.hostname_text.update()
        self.subnetmask_text.update()
        self.mac_text.update()
        self.gateway_text.update()
        self.dns_pri_text.update()
        self.dns_sec_text.update()
