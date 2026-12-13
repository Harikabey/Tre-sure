import argparse
import json
import sys
from pathlib import Path
from urllib.parse import quote_plus

from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtWebEngineWidgets import (
    QWebEnginePage,
    QWebEngineSettings,
    QWebEngineView,
)
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox


POLICY_PATH = Path(__file__).with_name("policies.json")
SEARCH_ENGINES = {
    "duckduckgo": "https://duckduckgo.com/?q={query}",
    "google": "https://www.google.com/search?q={query}",
    "bing": "https://www.bing.com/search?q={query}",
}
DEFAULT_PERMISSIONS = {
    "javascript": True,
    "local_storage": True,
    "plugins": False,
    "clipboard": False,
    "geolocation": False,
    "camera": False,
    "microphone": False,
    "screen_capture": False,
    "notifications": False,
}


def read_policy():
    try:
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"{POLICY_PATH} okunamadı: {error}") from error

    if not isinstance(policy, dict):
        raise ValueError("Politika dosyasının kökü bir JSON nesnesi olmalıdır.")

    allowed_sites = policy.get("allowed_sites")
    if not isinstance(allowed_sites, list) or not all(
        isinstance(site, str) and site.strip() for site in allowed_sites
    ):
        raise ValueError("'allowed_sites', site adlarından oluşan bir liste olmalıdır.")

    search_engine = policy.get("search_engine", "duckduckgo")
    if not isinstance(search_engine, str) or search_engine not in SEARCH_ENGINES:
        raise ValueError(
            "'search_engine' duckduckgo, google veya bing değerlerinden biri olmalıdır."
        )

    permissions = policy.get("api_permissions", {})
    if not isinstance(permissions, dict):
        raise ValueError("'api_permissions' bir JSON nesnesi olmalıdır.")
    unknown_permissions = set(permissions) - set(DEFAULT_PERMISSIONS)
    if unknown_permissions:
        raise ValueError(
            f"Bilinmeyen API izinleri: {', '.join(sorted(unknown_permissions))}"
        )
    if not all(isinstance(value, bool) for value in permissions.values()):
        raise ValueError("'api_permissions' değerleri true veya false olmalıdır.")

    normalized_sites = []
    for site in allowed_sites:
        site = site.strip().lower().rstrip(".")
        if site == "*":
            normalized_sites.append(site)
            continue
        if site.startswith("*."):
            site = site[2:]
        if "*" in site or "/" in site or ":" in site:
            raise ValueError(f"Geçersiz site kuralı: {site}")
        try:
            site = site.encode("idna").decode("ascii")
        except UnicodeError as error:
            raise ValueError(f"Geçersiz site kuralı: {site}") from error
        if not site:
            raise ValueError("Boş site kuralına izin verilmez.")
        labels = site.split(".")
        if any(
            not label
            or len(label) > 63
            or label.startswith("-")
            or label.endswith("-")
            or not label.replace("-", "").isalnum()
            for label in labels
        ):
            raise ValueError(f"Geçersiz site kuralı: {site}")
        normalized_sites.append(site)

    return {
        "allowed_sites": normalized_sites,
        "search_engine": search_engine,
        "api_permissions": {**DEFAULT_PERMISSIONS, **permissions},
    }


class PolicyPage(QWebEnginePage):
    def __init__(self, browser):
        super().__init__(browser.view)
        self.browser = browser
        self.featurePermissionRequested.connect(self._handle_permission)

    def acceptNavigationRequest(self, url, navigation_type, is_main_frame):
        if url.scheme().lower() not in ("http", "https"):
            return url.toString() == "about:blank"
        if not url.host():
            return False
        try:
            policy = read_policy()
        except ValueError as error:
            self.browser.show_error("Politika okunamadı", str(error))
            return False

        if self.browser.site_is_allowed(url.host(), policy["allowed_sites"]):
            self.browser.apply_permissions(policy["api_permissions"])
            return True

        if is_main_frame:
            self.browser.show_error(
                "Siteye izin verilmedi",
                f"{url.host()} adresi apps/tre-tarayici/policies.json içinde izinli değil.",
            )
        return False

    def _handle_permission(self, origin, feature):
        try:
            policy = read_policy()
        except ValueError as error:
            self.browser.show_error("Politika okunamadı", str(error))
            self.setFeaturePermission(
                origin,
                feature,
                QWebEnginePage.PermissionPolicy.PermissionDeniedByUser,
            )
            return
        permission_names = {
            QWebEnginePage.Feature.Geolocation: ("geolocation",),
            QWebEnginePage.Feature.MediaAudioCapture: ("microphone",),
            QWebEnginePage.Feature.MediaVideoCapture: ("camera",),
            QWebEnginePage.Feature.MediaAudioVideoCapture: ("camera", "microphone"),
            QWebEnginePage.Feature.DesktopVideoCapture: ("screen_capture",),
            QWebEnginePage.Feature.DesktopAudioVideoCapture: (
                "screen_capture",
                "microphone",
            ),
            QWebEnginePage.Feature.Notifications: ("notifications",),
        }
        required_permissions = permission_names.get(feature, ())
        allowed = bool(required_permissions) and all(
            policy["api_permissions"][name] for name in required_permissions
        )
        permission = (
            QWebEnginePage.PermissionPolicy.PermissionGrantedByUser
            if allowed
            else QWebEnginePage.PermissionPolicy.PermissionDeniedByUser
        )
        self.setFeaturePermission(origin, feature, permission)


class TreTarayici(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tre Tarayıcı")
        self.view = QWebEngineView(self)
        self.setCentralWidget(self.view)
        self.page = PolicyPage(self)
        self.view.setPage(self.page)

    @staticmethod
    def site_is_allowed(host, allowed_sites):
        host = host.lower().rstrip(".")
        return any(
            site == "*" or host == site or host.endswith(f".{site}")
            for site in allowed_sites
        )

    def apply_permissions(self, permissions):
        settings = self.view.settings()
        settings.setAttribute(
            QWebEngineSettings.JavascriptEnabled, permissions["javascript"]
        )
        settings.setAttribute(
            QWebEngineSettings.LocalStorageEnabled, permissions["local_storage"]
        )
        settings.setAttribute(QWebEngineSettings.PluginsEnabled, permissions["plugins"])
        settings.setAttribute(
            QWebEngineSettings.JavascriptCanAccessClipboard,
            permissions["clipboard"],
        )
        settings.setAttribute(
            QWebEngineSettings.JavascriptCanPaste, permissions["clipboard"]
        )

    def show_error(self, title, message):
        QMessageBox.warning(self, title, message)

    def open_url(self, url):
        self.view.setUrl(url)

    def open_site(self, address):
        url = QUrl.fromUserInput(address)
        if url.scheme().lower() not in ("http", "https") or not url.host():
            raise ValueError("Yalnızca geçerli http:// veya https:// adresleri açılabilir.")
        self.open_url(url)

    def search(self, query):
        if not query.strip():
            raise ValueError("Arama sorgusu boş olamaz.")
        policy = read_policy()
        self.apply_permissions(policy["api_permissions"])
        address = SEARCH_ENGINES[policy["search_engine"]].format(
            query=quote_plus(query)
        )
        self.open_url(QUrl(address))


def main():
    parser = argparse.ArgumentParser(description="Tam ekran Tre Tarayıcı")
    destination = parser.add_mutually_exclusive_group()
    destination.add_argument("--url", help="Tam ekranda açılacak web adresi")
    destination.add_argument("--search", help="Yapılandırılmış arama motorunda ara")
    arguments = parser.parse_args()

    QApplication.setAttribute(Qt.AA_UseSoftwareOpenGL, True)
    application = QApplication(sys.argv[:1])
    application.setStyle("Fusion")
    browser = TreTarayici()
    try:
        policy = read_policy()
        browser.apply_permissions(policy["api_permissions"])
        if arguments.url is not None:
            browser.open_site(arguments.url)
        elif arguments.search is not None:
            browser.search(arguments.search)
        else:
            homepage = SEARCH_ENGINES[policy["search_engine"]].format(query="")
            browser.open_url(QUrl(homepage))
    except ValueError as error:
        browser.show_error("Tre Tarayıcı başlatılamadı", str(error))
        return 1

    browser.showFullScreen()
    return application.exec_()


if __name__ == "__main__":
    sys.exit(main())
