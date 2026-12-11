import math
import numpy as np
import open3d as o3d
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
from open3d.visualization.rendering import MaterialRecord
from visualization.renderer import Open3DScene

class PointCloudViewport(QWidget):
    """Open3D off-screen renderer presented inside a Qt widget.

    Mouse: left-drag orbit, right-drag pan, wheel zoom.
    """
    def __init__(self):
        super().__init__()
        self.setMinimumSize(500, 400)
        self.image_label = QLabel("Load a point cloud to begin")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("background:#10151d;color:#8b98a9;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.image_label)

        self.scene = Open3DScene()
        self.renderer = None
        self.layers = {}
        self.point_size = 2.0
        self.center = np.zeros(3)
        self.radius = 5.0
        self.yaw = 0.8
        self.pitch = 0.35
        self.last_pos = None
        self._render_timer = QTimer(self)
        self._render_timer.timeout.connect(self.render_frame)
        self._render_timer.start(80)

    def showEvent(self, event):
        super().showEvent(event)
        self._ensure_renderer()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._ensure_renderer()

    def _ensure_renderer(self):
        w, h = max(1, self.width()), max(1, self.height())
        if self.renderer is None:
            try:
                self.renderer = o3d.visualization.rendering.OffscreenRenderer(w, h)
                self.renderer.scene.set_background([0.055, 0.075, 0.105, 1.0])
                self.renderer.scene.scene.set_sun_light(
                    [0.577, -0.577, -0.577], [1.0, 1.0, 1.0], 75000
                )
                self.renderer.scene.scene.enable_sun_light(True)
            except Exception as exc:
                self.image_label.setText(
                    "Open3D renderer could not initialize.\n"
                    "Check your graphics driver / OpenGL support.\n\n" + str(exc)
                )
                return
        else:
            self.renderer = o3d.visualization.rendering.OffscreenRenderer(w, h)
            self.renderer.scene.set_background([0.055, 0.075, 0.105, 1.0])
            for layer_id, cloud in self.layers.items():
                self._add_geometry(layer_id, cloud)

    def add_cloud(self, layer):
        self.layers[layer.id] = self.scene.prepare(layer)
        self._add_geometry(layer.id, self.layers[layer.id])
        self._fit_camera()

    def _add_geometry(self, layer_id, cloud):
        if self.renderer is None:
            return
        if self.renderer.scene.has_geometry(layer_id):
            self.renderer.scene.remove_geometry(layer_id)
        material = MaterialRecord()
        material.shader = "defaultUnlit"
        material.point_size = self.point_size
        self.renderer.scene.add_geometry(layer_id, cloud, material)

    def update_cloud(self, layer):
        self.layers[layer.id] = self.scene.prepare(layer)
        self._add_geometry(layer.id, self.layers[layer.id])

    def remove_cloud(self, layer_id):
        self.layers.pop(layer_id, None)
        if self.renderer is not None and self.renderer.scene.has_geometry(layer_id):
            self.renderer.scene.remove_geometry(layer_id)
        self._fit_camera()

    def set_visibility(self, layer_id, visible):
        if self.renderer is not None and self.renderer.scene.has_geometry(layer_id):
            self.renderer.scene.show_geometry(layer_id, visible)

    def set_point_size(self, value):
        self.point_size = float(value)
        if self.renderer is not None:
            for layer_id, cloud in self.layers.items():
                self._add_geometry(layer_id, cloud)

    def _fit_camera(self):
        all_points = [np.asarray(c.points) for c in self.layers.values() if len(c.points)]
        if not all_points:
            return
        points = np.concatenate(all_points, axis=0)
        self.center = (points.min(axis=0) + points.max(axis=0)) / 2
        self.radius = max(float(np.linalg.norm(points.max(axis=0) - points.min(axis=0))) / 2, 0.5)

    def reset_camera(self):
        self.yaw, self.pitch = 0.8, 0.35
        self._fit_camera()

    def _camera(self):
        cp = math.cos(self.pitch)
        direction = np.array([
            cp * math.cos(self.yaw),
            cp * math.sin(self.yaw),
            math.sin(self.pitch)
        ])
        eye = self.center + direction * self.radius * 3.0
        up = np.array([0.0, 0.0, 1.0])
        self.renderer.setup_camera(60.0, self.center, eye, up)

    def render_frame(self):
        if self.renderer is None or not self.layers:
            return
        try:
            self._camera()
            image = np.asarray(self.renderer.render_to_image())
            image = np.ascontiguousarray(image)
            h, w = image.shape[:2]
            qimage = QImage(image.data, w, h, image.strides[0], QImage.Format_RGB888).copy()
            self.image_label.setPixmap(QPixmap.fromImage(qimage).scaled(
                self.image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            ))
        except Exception:
            pass

    def mousePressEvent(self, event):
        self.last_pos = event.position().toPoint()

    def mouseMoveEvent(self, event):
        if self.last_pos is None:
            return
        pos = event.position().toPoint()
        delta = pos - self.last_pos
        self.last_pos = pos
        if event.buttons() & Qt.LeftButton:
            self.yaw -= delta.x() * 0.008
            self.pitch = np.clip(self.pitch + delta.y() * 0.008, -1.45, 1.45)
        elif event.buttons() & Qt.RightButton:
            scale = self.radius * 0.002
            right = np.array([-math.sin(self.yaw), math.cos(self.yaw), 0])
            up = np.array([0, 0, 1])
            self.center += (-delta.x() * right + delta.y() * up) * scale

    def mouseReleaseEvent(self, event):
        self.last_pos = None

    def wheelEvent(self, event):
        factor = 0.9 if event.angleDelta().y() > 0 else 1.1
        self.radius = max(0.05, self.radius * factor)
