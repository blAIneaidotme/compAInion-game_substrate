import QtQuick
import QtQuick.Window
import org.kde.layershell 1.0 as LayerShell

Window {
    id: overlay

    objectName: "compainionOverlay"
    title: "CompAInion Overlay"
    visible: true
    color: "transparent"
    flags: Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus

    property bool expanded: false
    property real launcherX: 24
    property real launcherY: 24
    property real dragStartX: 24
    property real dragStartY: 24

    width: expanded ? 380 : 72
    height: expanded ? 180 : 72

    LayerShell.Window.anchors: LayerShell.Window.AnchorTop | LayerShell.Window.AnchorLeft
    LayerShell.Window.margins: Qt.margins(launcherX, launcherY, 0, 0)
    LayerShell.Window.layer: LayerShell.Window.LayerTop
    LayerShell.Window.exclusionZone: -1
    LayerShell.Window.keyboardInteractivity: LayerShell.Window.KeyboardInteractivityNone
    LayerShell.Window.activateOnShow: false

    Rectangle {
        id: panel
        visible: overlay.expanded
        width: 380
        height: 180
        radius: 18
        color: "#e9161d2a"
        border.width: 1
        border.color: "#5d7690"

        Text {
            x: 84
            y: 24
            text: "CompAInion"
            color: "#f4f7fb"
            font.pixelSize: 21
            font.weight: Font.DemiBold
        }

        Text {
            x: 84
            y: 59
            width: 270
            text: "Configuration interface\n\nClick the launcher to close this panel."
            color: "#c7d1dc"
            font.pixelSize: 14
            lineHeight: 1.25
            wrapMode: Text.WordWrap
        }
    }

    Rectangle {
        id: launcher
        x: overlay.expanded ? 12 : 4
        y: overlay.expanded ? 12 : 4
        width: 64
        height: 64
        radius: width / 2
        color: "#ed263d54"
        border.width: 2
        border.color: "#d5e8f6"

        Rectangle {
            anchors.centerIn: parent
            width: 42
            height: 42
            radius: 21
            color: "#ff6b4f"

            Text {
                anchors.centerIn: parent
                text: "C"
                color: "white"
                font.pixelSize: 26
                font.weight: Font.Bold
            }
        }

        MouseArea {
            id: launcherClick
            anchors.fill: parent
            acceptedButtons: Qt.LeftButton
            onClicked: overlay.expanded = !overlay.expanded
        }

        // Right-button dragging moves only the launcher surface. The left
        // click remains a clean toggle and ordinary game input is untouched
        // everywhere outside the visible launcher/panel mask.
        DragHandler {
            id: launcherDrag
            target: null
            acceptedButtons: Qt.RightButton

            onActiveChanged: {
                if (active) {
                    overlay.dragStartX = overlay.launcherX
                    overlay.dragStartY = overlay.launcherY
                }
            }

            onTranslationChanged: {
                if (active) {
                    overlay.launcherX = Math.max(0, overlay.dragStartX + translation.x)
                    overlay.launcherY = Math.max(0, overlay.dragStartY + translation.y)
                }
            }
        }
    }
}
