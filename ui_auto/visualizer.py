import sys
import uiautomation as auto
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QScrollArea, QPushButton,
    QFrame, QTreeWidget, QTreeWidgetItem, QHBoxLayout, QGridLayout, QTextEdit
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QTextCharFormat, QTextCursor, QTextFormat, QFont


def scan_ui_elements():
    """Scans the UI tree (3 layers deep) and returns data structures for both the boxes and tree."""
    root = auto.GetRootControl()
    windows_data = []
    tree_data = []

    for w in root.GetChildren():
        win_info = {
            "Name": w.Name,
            "AutomationId": w.AutomationId,
            "ClassName": w.ClassName,
            "ControlType": w.ControlTypeName,
            "BoundingRect": str(w.BoundingRectangle),
            "IsEnabled": w.IsEnabled,
            "IsOffscreen": w.IsOffscreen,
            "Children": []
        }

        for c in w.GetChildren():
            child_info = {
                "Name": c.Name,
                "AutomationId": c.AutomationId,
                "ClassName": c.ClassName,
                "ControlType": c.ControlTypeName,
                "BoundingRect": str(c.BoundingRectangle),
                "IsEnabled": c.IsEnabled,
                "IsOffscreen": c.IsOffscreen,
                "Children": []
            }

            for gc in c.GetChildren():
                grandchild_info = {
                    "Name": gc.Name,
                    "AutomationId": gc.AutomationId,
                    "ClassName": gc.ClassName,
                    "ControlType": gc.ControlTypeName,
                    "BoundingRect": str(gc.BoundingRectangle),
                    "IsEnabled": gc.IsEnabled,
                    "IsOffscreen": gc.IsOffscreen,
                }
                child_info["Children"].append(grandchild_info)

            win_info["Children"].append(child_info)

        windows_data.append(win_info)
        tree_data.append(win_info)

    return windows_data, tree_data


class UIAutomationVisualizer(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("UI Automation Visualizer")
        self.setGeometry(100, 100, 1100, 2000)  # twice as tall

        # Make the whole app scrollable (everything inside one vertical scroll)
        main_scroll = QScrollArea()
        main_scroll.setWidgetResizable(True)
        outer_layout = QVBoxLayout(self)
        outer_layout.addWidget(main_scroll)

        # The container that holds everything (boxes + tree + legend)
        main_container = QWidget()
        main_scroll.setWidget(main_container)

        # This is the vertical layout for everything inside the scroll
        layout = QVBoxLayout(main_container)


        self.rescan_button = QPushButton("🔄 Rescan UI Elements")
        self.rescan_button.clicked.connect(self.load_data)
        layout.addWidget(self.rescan_button)

        # Scroll area for boxes
        self.scroll_area_boxes = QScrollArea()
        self.scroll_area_boxes.setWidgetResizable(True)
        layout.addWidget(self.scroll_area_boxes, stretch=3)

        # Tree visualization area
        self.tree_area = QTextEdit()
        self.tree_area.setReadOnly(True)
        self.tree_area.setStyleSheet("background-color: #1e1e1e; color: #00ff5a; font-family: Consolas; font-size: 13px;")
        layout.addWidget(self.tree_area, stretch=2)

        # Legend panel
        self.legend = QFrame()
        self.legend.setFrameShape(QFrame.Box)
        self.legend.setStyleSheet(
            "QFrame { background-color: #f0f0f0; border-radius: 8px; padding: 8px; border: 1px solid #ccc; }"
        )
        leg_layout = QVBoxLayout()
        self.legend.setLayout(leg_layout)
        leg_layout.addWidget(QLabel("<b>Tree Node Legend:</b>"))
        leg_layout.addWidget(QLabel("• Each node in the tree shows:"))
        leg_layout.addWidget(QLabel("     Name (ControlTypeName)"))
        leg_layout.addWidget(QLabel(""))
        leg_layout.addWidget(QLabel("• Example:"))
        leg_layout.addWidget(QLabel("     Task View (ButtonControl)"))
        leg_layout.addWidget(QLabel(""))
        leg_layout.addWidget(QLabel("• Name → The visible name of the UI element"))
        leg_layout.addWidget(QLabel("• ControlTypeName → The type of UI element (Button, Pane, Edit, etc.)"))
        leg_layout.addWidget(QLabel("• Branch lines ├── │ └── → show parent–child relationships"))
        leg_layout.addWidget(QLabel(""))
        leg_layout.addWidget(QLabel("<i>Note:</i> Additional attributes (ClassName, AutomationId, etc.) are shown in the top boxes section above."))

        layout.addWidget(self.legend, alignment=Qt.AlignRight)

        self.load_data()

    def load_data(self):
        windows_data, tree_data = scan_ui_elements()

        # --- Top half boxes ---
        box_container = QWidget()
        grid = QGridLayout()
        grid.setSpacing(20)
        box_container.setLayout(grid)

        colors = ["#e8f5ff", "#fff9e6"]

        for i, win in enumerate(windows_data):
            box = QFrame()
            color = colors[i % 2]
            box.setStyleSheet(f"""
                QFrame {{
                    background-color: {color};
                    border: 1px solid #aaa;
                    border-radius: 10px;
                    padding: 10px;
                }}
            """)
            box_layout = QVBoxLayout()
            box.setLayout(box_layout)

            def fmt(v): return v if v else "(None)"

            info_lines = [
                f"<b>Name:</b> {fmt(win['Name'])}",
                f"<b>ControlType:</b> {fmt(win['ControlType'])}",
                f"<b>ClassName:</b> {fmt(win['ClassName'])}",
                f"<b>AutomationId:</b> {fmt(win['AutomationId'])}",
                f"<b>BoundingRect:</b> {fmt(win['BoundingRect'])}",
                f"<b>IsEnabled:</b> {win['IsEnabled']} | <b>IsOffscreen:</b> {win['IsOffscreen']}",
                f"<b>Children:</b> {len(win['Children'])}"
            ]
            for line in info_lines:
                label = QLabel(line)
                label.setStyleSheet("color: #333;")
                box_layout.addWidget(label)

            grid.addWidget(box, i // 2, i % 2)

        self.scroll_area_boxes.setWidget(box_container)

        # --- Bottom tree visualization (text-based with green lines) ---
        text_lines = ["Root (Desktop)"]  
        for win in tree_data:
            text_lines.append(f"└── {win['Name']} ({win['ControlType']})")
            for c in win["Children"]:
                text_lines.append(f"    │")
                text_lines.append(f"    ├── {c['Name']} ({c['ControlType']})")
                for gc in c["Children"]:
                    text_lines.append(f"    │    ├── {gc['Name']} ({gc['ControlType']})")
            text_lines.append("")

        tree_text = "\n".join(text_lines)
        self.tree_area.setPlainText(tree_text)

        self.scroll_area_boxes.setFixedHeight(1000)
        self.tree_area.setFixedHeight(800)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    visualizer = UIAutomationVisualizer()
    visualizer.show()
    sys.exit(app.exec_())
