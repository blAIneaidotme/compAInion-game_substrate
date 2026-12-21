"""Launch the Qt Quick / KDE LayerShell companion overlay.

Run from the repository root with::

    python3 -m compainion_config.overlay

PySide6 must use a Qt Wayland runtime compatible with the installed KDE
LayerShellQt plugin and QML module.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def main() -> int:
    try:
        from PySide6.QtCore import QCoreApplication, QRect, QTimer, QUrl
        from PySide6.QtGui import QGuiApplication, QRegion
        from PySide6.QtQml import QQmlApplicationEngine
    except ImportError as error:
        print(
            "The overlay requires PySide6. Install or provide a PySide6 build "
            "compatible with the system Qt 6.11.1 LayerShellQt plugin.",
            file=sys.stderr,
        )
        print(f"Import detail: {error}", file=sys.stderr)
        return 2

    if not os.environ.get("WAYLAND_DISPLAY"):
        print("The overlay requires a Wayland session with KDE LayerShellQt.", file=sys.stderr)
        return 2

    # These must be set before QGuiApplication creates the platform window.
    os.environ["QT_QPA_PLATFORM"] = "wayland"
    os.environ["QT_WAYLAND_SHELL_INTEGRATION"] = "layer-shell"
    system_plugins = Path("/usr/lib/qt6/plugins")
    if system_plugins.is_dir():
        QCoreApplication.addLibraryPath(str(system_plugins))

    app = QGuiApplication(sys.argv)
    app.setApplicationName("CompAInion Overlay")
    engine = QQmlApplicationEngine()

    # The installed KDE module is a system Qt QML plugin. A PySide6 runtime
    # must be ABI-compatible with this module for native Wayland layer-shell.
    system_qml = Path("/usr/lib/qt6/qml")
    if system_qml.is_dir():
        engine.addImportPath(str(system_qml))

    qml_path = Path(__file__).with_name("overlay.qml")
    engine.load(QUrl.fromLocalFile(str(qml_path)))
    if not engine.rootObjects():
        print(
            "Could not load the overlay. Confirm that PySide6, the Qt Wayland "
            "platform plugin, and org.kde.layershell are ABI-compatible.",
            file=sys.stderr,
        )
        return 2

    window = engine.rootObjects()[0]

    def update_pointer_region(_expanded: bool | None = None) -> None:
        """Limit the native window input region to its visible UI footprint."""
        expanded = bool(window.property("expanded"))
        if expanded:
            region = QRegion(QRect(0, 0, 380, 180))
        else:
            # The launcher is a circle inside this transparent window.
            region = QRegion(QRect(4, 4, 64, 64), QRegion.Ellipse)
        window.setMask(region)

    window.expandedChanged.connect(
        lambda expanded: QTimer.singleShot(0, lambda: update_pointer_region(expanded))
    )
    QTimer.singleShot(0, update_pointer_region)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
