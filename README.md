# Aurora-3D-reconstruction
3D Reconstruction

## Single Frame 
1. Calibrating the camera using opencv calibrateCamera function
2. Conversion of video stream into image frames.
![An image frame](images/figure_1.png)
3. Load in depth image. If depth sensors(active or passive) will be absent we infer depth using vision techniques like depthhanything model
![Image depth](depth/depth0.png) 
4. Convert the image frame and depth map into a point cloud data
![Point Cloud Image](images/pcd1.png)
![Point Cloud Image](images/pcd2.png)

Setbacks: 
- Uncertain if we're going hardware route or AI route.
- Depthanything model is too slow for the AI route, we need to modify it and make it run on the edge with at least 75fps.
- 3D reconstruction is pretty huge to learn for a week. I'll give it a time frame of 6 weeks because
it requires little bit of knowledge on SLAM and Planning. 
For multi frame reconstruction extra information to learn:
- Feature matching
- sfm: To track camera motion and where each points fall in the new frame.
- SLAM: To determine the pose of the camera as well as the points if in motion before applying ICP
- ICP: to combine the frames so they line up.
- NeRF: To create new view angles.
- 3D gaussian splatting: For high realistic views
