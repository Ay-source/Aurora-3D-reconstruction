import torch
import torch.nn as nn
import numpy as np
from transformers import pipeline
from PIL import Image

def load_depth_model(model_name="depth-anything/Depth-Anything-V2-Base-hf"):
    """
    Loads the model for estimating the depth map
    """
    device = 0 if torch.cuda.is_available() else -1
    return pipeline(
        task="depth-estimation",
        model=model_name,
        device=device,
    )


def estimate_depth(image, model, save_path=None):
    """
    Estimate a depth map from an RGB image
    """
    #image = Image.open(image_path).convert("RGB")
    image = Image.fromarray(image)
    prediction = model(image)
    depth = np.array(prediction["depth"]).astype(np.float32)
    if save_path is not None:
        depth_vis = depth - depth.min()
        depth_vis /= depth_vis.max()
        depth_vis = (255 * depth_vis).astype(np.uint8)
        Image.fromarray(depth_vis).save(save_path)
    return depth