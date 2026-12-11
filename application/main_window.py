from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter,
    QFileDialog, QMessageBox, QLabel, QToolBar, QStatusBar
)
from PySide6.QtGui import QAction
from interface.scene_panel import ScenePanel
from interface.properties_panel import PropertiesPanel
from visualization.viewport import PointCloudViewport
from pointcloud.manager import PointCloudManager
from application.application_controller import ApplicationController
from resources.styles import DARK_STYLE

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PointCloud Studio")
        self.resize(1440, 900)
        self.setStyleSheet(DARK_STYLE)

        self.manager = PointCloudManager()
        self.viewport = PointCloudViewport()
        self.scene_panel = ScenePanel()
        self.properties_panel = PropertiesPanel()
        self.controller = ApplicationController(
            self.manager, self.viewport, self.scene_panel, self.properties_panel
        )

        self._build_toolbar()
        self._build_layout()
        self._connect_signals()
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Ready | Load a PCD, PLY or XYZ point cloud")

    def _build_toolbar(self):
        toolbar = QToolBar("Main toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        open_action = QAction("Open", self)
        open_action.triggered.connect(self.open_files)
        toolbar.addAction(open_action)

        reset_action = QAction("Reset camera", self)
        reset_action.triggered.connect(self.viewport.reset_camera)
        toolbar.addAction(reset_action)

        clear_action = QAction("Clear scene", self)
        clear_action.triggered.connect(self.controller.clear_scene)
        toolbar.addAction(clear_action)

    def _build_layout(self):
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(self.scene_panel)
        splitter.addWidget(self.viewport)
        splitter.addWidget(self.properties_panel)
        splitter.setSizes([250, 900, 290])
        self.setCentralWidget(splitter)

    def _connect_signals(self):
        self.scene_panel.layer_selected.connect(self.controller.select_layer)
        self.scene_panel.visibility_changed.connect(self.controller.set_visibility)
        self.scene_panel.remove_requested.connect(self.controller.remove_layer)
        self.properties_panel.point_size_changed.connect(self.viewport.set_point_size)
        self.properties_panel.color_mode_changed.connect(self.controller.set_color_mode)

    def open_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Open point clouds", "",
            "Point clouds (*.pcd *.ply *.xyz *.xyzn *.xyzrgb *.pts);;All files (*)"
        )
        if not paths:
            return
        for path in paths:
            try:
                layer = self.manager.load(path)
                self.controller.add_layer(layer)
            except Exception as exc:
                QMessageBox.warning(self, "Could not load point cloud", f"{path}\n\n{exc}")
        self._update_status()

    def _update_status(self):
        count = sum(len(layer.cloud.points) for layer in self.manager.layers.values())
        self.statusBar().showMessage(
            f"{len(self.manager.layers)} layer(s) | {count:,} total points"
        )
