import open3d as o3d
import cv2
import numpy as np


def image2d_to_3d(rgb, depth, fx=525.0, fy=525.0, cx=None, cy=None):
    """
    Convert RGB image and depth map to an Open3D PointCloud.
    """
    #rgb = cv2.imread(rgb_path)
    #rgb = cv2.cvtColor(rgb, cv2.COLOR_BGR2RGB)
    h, w = depth.shape
    if cx is None:
        cx = w / 2
    if cy is None:
        cy = h / 2
    points = []
    colors = []
    for v in range(h):
        for u in range(w):
            z = depth[v, u]
            if z <= 0:
                continue
            x = (u - cx) * z / fx
            y = (v - cy) * z / fy
            points.append([x, y, z])
            colors.append(rgb[v, u] / 255.0)
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(
        np.asarray(points)
    )
    pcd.colors = o3d.utility.Vector3dVector(
        np.asarray(colors)
    )
    T = np.array([
        [1,  0,  0, 0],
        [0, -1,  0, 0],
        [0,  0, -1, 0],
        [0,  0,  0, 1]
    ])
    pcd.transform(T)
    return pcd

def save_pointcloud(pcd, filename="output.pcd"):
    o3d.io.write_point_cloud(filename, pcd)


def visualize_pointcloud(pcd):
    o3d.visualization.draw_geometries([pcd])