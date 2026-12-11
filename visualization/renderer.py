import numpy as np
import open3d as o3d
from pointcloud.color_mapping import apply_color_mode

class Open3DScene:
    def __init__(self):
        self.geometries = {}

    def prepare(self, layer):
        cloud = o3d.geometry.PointCloud(layer.cloud)
        if layer.color_mode in ("height", "intensity"):
            # Color a copy so switching modes does not destroy source RGB data.
            apply_color_mode(type("LayerView", (), {
                "cloud": cloud, "intensity": layer.intensity
            })(), layer.color_mode)
        elif not cloud.has_colors():
            cloud.paint_uniform_color([0.72, 0.78, 0.86])
        return cloud
