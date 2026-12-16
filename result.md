對於 pipeline_matching.py 中變數的結構：

sample （輸入的相機參數）符合下列 JSON 格式：
> sample['K'] 會進行 scale（見 datasets\semcitylocked.py -> SemCityLockeDDataset.__iter__）
> fx, cx 縮放 render_w / img_w。fy, cy 縮放 render_h / img_h
```json
{
    "img_name": "top.png.jpg",
    "img_path": "data\\SemCityLockeD_GoogleEarth_01\\Query_image\\top.png.jpg",
    "K": "3x3 K-matrix (intrinsic parameter)", 
    "w2c_gt": "GT 的 4x4 w2c extrinsic parameter", 
    "gt_pose": "GT 的 CameraPose 物件", 
    "w2c_gps": "GPS 記錄的 4x4 w2c extrinsic parameter",
    "src_W": 1172,
    "src_H": 1037
}
```

vis_data 符合下列 JSON 格式：
- img_A -> 原UAV影像估計出來的Normal
- img_B -> 從目前視角下渲染出的 proxy normal，因為本演算法使用多輪 render and match，所以 img_B 會有多張
- H_mat -> Homography
``` json
{
  "history": [
    {
      "img_B_rgb": "(240, 320, 3) numpy array",
      "metrics": {
        "t_err": 0.0,
        "r_err": 0.0,
        "edge_align": 0.21229003369808197,
        "match_inliers": 462,
        "pnp_inliers": 469,
        "inlier_A": "(462, 2) numpy array",
        "inlier_B": "(462, 2) numpy array",
        "match_A": "(776, 2) numpy array",
        "match_B": "(776, 2) numpy array",
        "match_conf": "(776,) numpy array"
      },
      "H_mat": "(3, 3) numpy array"
    },
    { ... }
  ],
  "img_A_rgb": "(240, 320, 3) numpy array",
  "img_gt_rgb": "(240, 320, 3) numpy array"
}
```