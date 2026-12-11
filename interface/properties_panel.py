from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QComboBox, QSpinBox, QFormLayout

class PropertiesPanel(QWidget):
    point_size_changed = Signal(int)
    color_mode_changed = Signal(str)

    def __init__(self):
        super().__init__()
        self.setMinimumWidth(240)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("PROPERTIES"))
        self.name = QLabel("No layer selected")
        layout.addWidget(self.name)

        form = QFormLayout()
        self.points = QLabel("—")
        self.bounds = QLabel("—")
        form.addRow("Points", self.points)
        form.addRow("Bounds", self.bounds)
        layout.addLayout(form)

        self.color_mode = QComboBox()
        self.color_mode.addItems(["Original / RGB", "Height (Z)", "Intensity"])
        self.color_mode.currentTextChanged.connect(self._color_changed)
        layout.addWidget(QLabel("Color mapping"))
        layout.addWidget(self.color_mode)

        self.point_size = QSpinBox()
        self.point_size.setRange(1, 10)
        self.point_size.setValue(2)
        self.point_size.valueChanged.connect(self.point_size_changed.emit)
        layout.addWidget(QLabel("Point size"))
        layout.addWidget(self.point_size)
        layout.addStretch()

    def set_layer(self, layer):
        if layer is None:
            self.name.setText("No layer selected")
            self.points.setText("—")
            self.bounds.setText("—")
            return
        self.name.setText(layer.name)
        self.points.setText(f"{len(layer.cloud.points):,}")
        if len(layer.cloud.points):
            import numpy as np
            pts = np.asarray(layer.cloud.points)
            lo, hi = pts.min(axis=0), pts.max(axis=0)
            self.bounds.setText(
                f"X {lo[0]:.2f}..{hi[0]:.2f}\n"
                f"Y {lo[1]:.2f}..{hi[1]:.2f}\n"
                f"Z {lo[2]:.2f}..{hi[2]:.2f}"
            )

    def _color_changed(self, text):
        modes = {
            "Original / RGB": "original",
            "Height (Z)": "height",
            "Intensity": "intensity"
        }
        self.color_mode_changed.emit(modes[text])
