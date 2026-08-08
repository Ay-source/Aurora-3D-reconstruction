import numpy as np
import matplotlib.pyplot as plt
import cv2
from moviepy import VideoFileClip
from vid_image_handler import video_to_images
from depth_estimate import *
from camera_calibration import camera_calibrate
from derive_pcd import *

# Convert video to image
video_path = "./test_video.mp4"
vid_to_images = video_to_images(video_path, fps=3)
image_frames =vid_to_images()
#plt.imshow(image_frames[100])
#plt.show()

# Camera Calibration
#print("Calibrating Camera...")
#camera_images_dir = "./camera_cal/*.jpg"
#nx = 9
#ny = 6
#calibration = camera_calibrate(camera_images_dir, nx, ny)
# Get the camera matrix
#camera_matrix = calibration()
#print(camera_matrix)
#print("Done")

model_name="depth-anything/Depth-Anything-V2-Base-hf"
model = load_depth_model(model_name)

for i, image in enumerate(image_frames):
    # Derive depth map of the image
    depth = estimate_depth(image, model, f"./depth/depth{i}.png")

    # Create point cloud data
    pcd = image2d_to_3d(image, depth)
    save_pointcloud(pcd, f"./pcd/scene{i}.pcd")
    #visualize_pointcloud(pcd)


# Gaussian Splatting