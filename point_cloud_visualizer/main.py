
import open3d as o3d
import numpy as np
import os

from open3d.visualization import gui
from open3d.visualization import rendering


class PointCloudApp:

    def __init__(self):

        gui.Application.instance.initialize()

        self.window = gui.Application.instance.create_window(
            "Aurora Robotics | 3D Reconstruction Software",
            1400,
            900
        )

        self.pcd = None
        self.pcd_path = None

        # Main layout
        self.logo_widget = None

        top_logo_path = "assets/Full_im.png"

        if os.path.exists(top_logo_path):
            top_logo = o3d.io.read_image(top_logo_path)
            self.logo_widget = gui.ImageWidget(top_logo)
            self.window.add_child(self.logo_widget)

        # Application title
        self.title = gui.Label("AURORA ROBOTICS")
        self.window.add_child(self.title)

        # Point cloud statistics
        self.stats = gui.Label("No point cloud loaded")
        self.window.add_child(self.stats)

        # Load button
        self.load_button = gui.Button("Load Point Cloud")
        self.load_button.set_on_clicked(self.load_pointcloud)
        self.window.add_child(self.load_button)

        # Reset camera button
        self.reset_button = gui.Button("Reset View")
        self.reset_button.set_on_clicked(self.reset_camera)
        self.window.add_child(self.reset_button)

        # 3D viewport
        self.scene_widget = gui.SceneWidget()
        self.scene_widget.scene = rendering.Open3DScene(
            self.window.renderer
        )

        self.scene_widget.scene.set_background(
            [0.08, 0.08, 0.08, 1.0]
        )

        self.window.add_child(self.scene_widget)

        self.window.set_on_layout(self._on_layout)

        # Coordinate frame
        self.add_coordinate_frame()

        # Automatically load an existing point cloud
        default_path = "../pcd/scene0.pcd"

        if os.path.exists(default_path):
            self.load_pointcloud_from_path(default_path)

        bottom_logo_path = "assets/Aurora.png"
        
        if os.path.exists(bottom_logo_path):
            bottom_logo = o3d.io.read_image(bottom_logo_path)
            self.logo_widget = gui.ImageWidget(bottom_logo)
            self.window.add_child(self.logo_widget)


    def _on_layout(self, layout_context):

        rect = self.window.content_rect

        header_height = 80

        if self.logo_widget:
            self.logo_widget.frame = gui.Rect(
                rect.x + 15,
                rect.y + 12,
                55,
                55
            )

        self.title.frame = gui.Rect(
            rect.x + 85,
            rect.y + 20,
            300,
            30
        )

        self.load_button.frame = gui.Rect(
            rect.x + rect.width - 260,
            rect.y + 18,
            130,
            35
        )

        self.reset_button.frame = gui.Rect(
            rect.x + rect.width - 120,
            rect.y + 18,
            105,
            35
        )

        self.scene_widget.frame = gui.Rect(
            rect.x,
            rect.y + header_height,
            rect.width,
            rect.height - header_height - 35
        )

        self.stats.frame = gui.Rect(
            rect.x + 15,
            rect.y + rect.height - 30,
            rect.width - 30,
            25
        )

    def add_coordinate_frame(self):

        frame = o3d.geometry.TriangleMesh.create_coordinate_frame(
            size=0.5
        )

        material = rendering.MaterialRecord()
        material.shader = "defaultLit"

        self.scene_widget.scene.add_geometry(
            "coordinate_frame",
            frame,
            material
        )

    def load_pointcloud(self):

        file_dialog = gui.FileDialog(
            gui.FileDialog.OPEN,
            "Select Point Cloud",
            self.window.theme
        )

        file_dialog.add_filter(
            ".ply .pcd .xyz .xyzn .xyzrgb",
            "Point Cloud Files"
        )

        file_dialog.add_filter(
            ".*",
            "All Files"
        )

        file_dialog.set_on_cancel(
            lambda: None
        )

        file_dialog.set_on_done(
            self._on_file_selected
        )

        self.window.show_dialog(file_dialog)

    def _on_file_selected(self, path):

        self.window.close_dialog()

        self.load_pointcloud_from_path(path)

    def load_pointcloud_from_path(self, path):

        try:

            pcd = o3d.io.read_point_cloud(path)

            if len(pcd.points) == 0:
                self.stats.text = "Error: Empty point cloud"
                return

            self.pcd = pcd
            self.pcd_path = path

            self.visualize(pcd)

            self.update_statistics()

        except Exception as e:

            self.stats.text = f"Loading failed: {e}"

    def visualize(self, pcd):

        if self.scene_widget.scene.has_geometry("pointcloud"):
            self.scene_widget.scene.remove_geometry("pointcloud")

        material = rendering.MaterialRecord()

        if pcd.has_colors():
            material.shader = "defaultUnlit"
        else:
            material.shader = "defaultUnlit"
            material.base_color = [0.7, 0.7, 0.7, 1.0]

        material.point_size = 2.0

        self.scene_widget.scene.add_geometry(
            "pointcloud",
            pcd,
            material
        )

        self.scene_widget.setup_camera(
            60,
            pcd.get_axis_aligned_bounding_box(),
            pcd.get_center()
        )

    def update_statistics(self):

        if self.pcd is None:
            return

        points = np.asarray(self.pcd.points)

        bbox = self.pcd.get_axis_aligned_bounding_box()

        dimensions = bbox.get_extent()

        self.stats.text = (
            f"Points: {len(points):,}  |  "
            f"Dimensions: "
            f"{dimensions[0]:.2f} x "
            f"{dimensions[1]:.2f} x "
            f"{dimensions[2]:.2f}  |  "
            f"File: {os.path.basename(self.pcd_path)}"
        )

    def reset_camera(self):

        if self.pcd is None:
            return

        self.scene_widget.setup_camera(
            60,
            self.pcd.get_axis_aligned_bounding_box(),
            self.pcd.get_center()
        )


    def run(self):

        gui.Application.instance.run()


if __name__ == "__main__":

    app = PointCloudApp()
    app.run()
