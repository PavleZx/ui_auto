import sys
import uiautomation as auto
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QScrollArea, QPushButton,
    QFrame, QTreeWidget, QTreeWidgetItem, QHBoxLayout, QGridLayout
)
from PyQt5.QtCore import Qt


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

        # Level 2: children of window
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

            # Level 3: grandchildren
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
        self.setGeometry(100, 100, 1000, 900)

        layout = QVBoxLayout()
        self.setLayout(layout)

        # Rescan button
        self.rescan_button = QPushButton("🔄 Rescan UI Elements")
        self.rescan_button.clicked.connect(self.load_data)
        layout.addWidget(self.rescan_button)

        # Scroll area for boxes (top half)
        self.scroll_area_boxes = QScrollArea()
        self.scroll_area_boxes.setWidgetResizable(True)
        layout.addWidget(self.scroll_area_boxes, stretch=3)

        # Tree view (bottom half)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Element Tree (3 Layers Deep)"])
        layout.addWidget(self.tree, stretch=2)

        self.load_data()

    def load_data(self):
        """Perform a fresh scan and rebuild both views."""
        windows_data, tree_data = scan_ui_elements()

        # --- Top half: element boxes ---
        box_container = QWidget()
        grid = QGridLayout()
        grid.setSpacing(12)
        box_container.setLayout(grid)

        for i, win in enumerate(windows_data):
            box = QFrame()
            box.setFrameShape(QFrame.Box)
            box.setStyleSheet("QFrame { background-color: #f0f0f0; border-radius: 8px; padding: 8px; }")
            box_layout = QVBoxLayout()
            box.setLayout(box_layout)

            def fmt(value):
                return value if value else "(None)"

            info_lines = [
                f"Name: {fmt(win['Name'])}",
                f"AutomationId: {fmt(win['AutomationId'])}",
                f"ClassName: {fmt(win['ClassName'])}",
                f"ControlType: {fmt(win['ControlType'])}",
                f"BoundingRect: {fmt(win['BoundingRect'])}",
                f"IsEnabled: {win['IsEnabled']}",
                f"IsOffscreen: {win['IsOffscreen']}",
                f"Children count: {len(win['Children'])}",
            ]
            for line in info_lines:
                box_layout.addWidget(QLabel(line))

            grid.addWidget(box, i // 2, i % 2)  # 2 columns

        self.scroll_area_boxes.setWidget(box_container)

        # --- Bottom half: Tree ---
        self.tree.clear()
        for win in tree_data:
            top_item = QTreeWidgetItem([
                f"{win['Name']} | {win['ClassName']} | {win['ControlType']}"
            ])
            self.tree.addTopLevelItem(top_item)

            for c in win["Children"]:
                child_item = QTreeWidgetItem([
                    f"{c['Name']} | {c['ClassName']} | {c['ControlType']}"
                ])
                top_item.addChild(child_item)

                for gc in c["Children"]:
                    grand_item = QTreeWidgetItem([
                        f"{gc['Name']} | {gc['ClassName']} | {gc['ControlType']}"
                    ])
                    child_item.addChild(grand_item)

        self.tree.expandAll()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    visualizer = UIAutomationVisualizer()
    visualizer.show()
    sys.exit(app.exec_())
