import uiautomation as auto
import time


print("\n--- Open Windows ---")
for w in auto.GetRootControl().GetChildren():
        print(f"Window: {w.Name}")
        print(f"  AutomationId: {w.AutomationId}")
        print(f"  ClassName: {w.ClassName}")
        print(f"  ControlTypeName: {w.ControlTypeName}")
        print(f"  BoundingRectangle: {w.BoundingRectangle}")
        children = w.GetChildren()
        for i, c in enumerate(children):
            print(f"    AutomationId: {c.AutomationId}")
            print(f"    ControlTypeName: {c.ControlTypeName}")
            print(f"    ClassName: {w.ClassName}")
            print(f"    ControlTypeName: {w.ControlTypeName}")
            print(f"    BoundingRectangle: {w.BoundingRectangle}")
            if i == len(children) - 1:  # If this is the last child
                break
            print("    ----")
