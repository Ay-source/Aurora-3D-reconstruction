# Aurora-3D-reconstruction
3D Reconstruction

## Single Frame 
- Calibrating the camera using opencv calibrateCamera function
- Conversion of video stream into image frames.
- Load in depth image.
- If depth sensors(active or passive) will be absent we infer depth using vision techniques like depthhanything model
- Convert the image frame and depth map into a point cloud data

Setbacks: 
- Uncertain if we're going hardware route or AI route.
- Depthanything model is too slow for the AI route, we need to make it modify and make it an edge AI running at least 75fps.
- 3D reconstruction is pretty huge for the multi frame view. 
For multi frame reconstruction:
- SLAM: To determine the pose of the camera if in motion before applying ICP
- ICP: to combine the frames
- NeRF
- 3D gaussian splatting
