"""
這個檔案用來將 OpenSfM 的 reconstruction.json 轉換成 UAVD4L-LoD 所需的格式。

GT_pose.txt (w2c convention) -> {name: 4x4 w2c ndarray}.
  Format: ``<name> <qw> <qx> <qy> <qz> <tx> <ty> <tz>`` where R,t are the
  world-to-camera transform (UAVD4L-LoD).

intrinsic.txt -> {img_name} PINHOLE {W} {H} {fx} {fy} {cx} {cy}.
Note: fx, fy, cx, cy are in pixels, not normalized.
"""

import argparse
import os
import json
import shutil
import numpy as np
from pathlib import Path
import cv2
import sys


def axis_angle_to_quaternion(axis: np.ndarray, angle: float) -> np.ndarray:
    """Convert a right-handed axis-angle rotation to a ``[w, x, y, z]`` quaternion."""
    axis = np.asarray(axis, dtype=np.float64)
    axis_norm = np.linalg.norm(axis)
    if axis_norm == 0.0:
        if angle == 0.0:
            return np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float64)
        raise ValueError("A non-zero rotation angle requires a non-zero axis.")

    half_angle = angle / 2.0
    return np.concatenate((
        [np.cos(half_angle)],
        axis / axis_norm * np.sin(half_angle),
    ))


def replace_extension_with(path: str, new_ext: str) -> str:
    return path[:path.rfind('.')] + '.' + new_ext



parser = argparse.ArgumentParser()
parser.add_argument("reconstruction_json", help="The path to the reconstruction.json file")
parser.add_argument("output_folder", help="The output folder for the query images and pose files")
args = parser.parse_args()

# 讀 reconstruction.json
# https://opensfm.readthedocs.io/en/latest/dataset.html#reconstruction-file-format
with open(args.reconstruction_json, encoding='utf8') as fp:
    RECONSTRUCTION_JSON = json.load(fp)

# Undistortion Image 放在 reconstruction.json 的同一層的 images 資料夾
SRC_IMG_FOLDER = os.path.dirname(args.reconstruction_json) + "/images"

# 輸出的位置
OUTPUT_ROOT_FOLDER = Path(args.output_folder)
if os.path.exists(OUTPUT_ROOT_FOLDER):
    if input(f"{OUTPUT_ROOT_FOLDER} already exists. Do you want to overwrite it? (y/n): ") != 'y':
        print("Aborting.")
        sys.exit(1)

os.makedirs(OUTPUT_ROOT_FOLDER, exist_ok=True)
QUERY_IMAGE_FOLDER = OUTPUT_ROOT_FOLDER / "Query_image"
if os.path.exists(QUERY_IMAGE_FOLDER):
    shutil.rmtree(QUERY_IMAGE_FOLDER)
os.makedirs(QUERY_IMAGE_FOLDER, exist_ok=True)
GT_pose_txt = open(OUTPUT_ROOT_FOLDER / "GT_pose.txt", 'w')
GPS_pose_add_error_txt = open(OUTPUT_ROOT_FOLDER / "GPS_pose_add_error.txt", 'w')
Intrinsic_txt = open(OUTPUT_ROOT_FOLDER / "intrinsic.txt", 'w')

for recon in RECONSTRUCTION_JSON:
    # recon['cameras'] -> 一個 dict 記錄每個相機的內參
    # recon['shots'] -> 一個 dict 記錄每個相片使用的相機內參及外參
    for img_name, shot_data in recon['shots'].items():
        # copy and convert image
        img = np.fromfile(os.path.join(SRC_IMG_FOLDER, img_name), dtype=np.uint8)
        img = cv2.imdecode(img, cv2.IMREAD_COLOR)

        output_img_name = replace_extension_with(img_name, 'jpg')
        cv2.imwrite(os.path.join(QUERY_IMAGE_FOLDER, output_img_name), img)

        # 外參
        # output GT_pose.txt & GPS_pose_add_error.txt (assume they are same)
        axis_angle = np.array(shot_data['rotation'])
        angle = np.linalg.norm(axis_angle)
        axis = axis_angle / angle
        quaternion = axis_angle_to_quaternion(axis, angle)
        T = shot_data['translation']

        GT_pose_txt.write(f"{output_img_name} {quaternion[0]} {quaternion[1]} {quaternion[2]} {quaternion[3]} {T[0]} {T[1]} {T[2]}\n")
        GPS_pose_add_error_txt.write(f"{output_img_name} {quaternion[0]} {quaternion[1]} {quaternion[2]} {quaternion[3]} {T[0]} {T[1]} {T[2]}\n")

        # 內參
        # output intrinsic.txt
        camera_data = recon['cameras'][shot_data['camera']]
        W, H = camera_data['width'], camera_data['height']
        fx, fy = camera_data['focal'], camera_data['focal'] # this is normalized focal length, so we need to multiply by max(W,H) to get the actual focal length in pixels
        Intrinsic_txt.write(f"{output_img_name} PINHOLE {W} {H} {fx * max(W, H)} {fy * max(W, H)} {W / 2} {H / 2}\n")
pass

