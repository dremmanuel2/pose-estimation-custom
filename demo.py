import argparse

import cv2
import numpy as np
import torch

from models.with_mobilenet import PoseEstimationWithMobileNet
from modules.keypoints import extract_keypoints, group_keypoints
from modules.load_state import load_state
from modules.pose import Pose, track_poses
from val import normalize, pad_width
import win32gui
import win32ui
import win32con
import win32api
import pyautogui
import numpy as np
from threading import Thread

class move(object): #我是一个类
    global dmo
    dmo=45
    global tmo
    tmo=0.10008
    def start(self):
        pyautogui.rightClick()
    # def jump(self):
    #     pyautogui.click(100, 200, clicks=1)
    def up(self):
        pyautogui.dragRel(0,-dmo,tmo)
        pyautogui.moveRel(0,dmo)
        print('up')
    def down(self):
        pyautogui.dragRel(0, dmo,tmo)
        pyautogui.moveRel(0, -dmo)
        print('down')
    def left(self):
        pyautogui.dragRel(-dmo, 0,tmo)
        pyautogui.moveRel(dmo, 0)
        print('left')
    def right(self):
        pyautogui.dragRel(dmo, 0,tmo)
        pyautogui.moveRel(-dmo, 0)
        print('right')
    def fun(self):
        pyautogui.doubleClick()

class ImageReader(object):
    def __init__(self, file_names):
        self.file_names = file_names
        self.max_idx = len(file_names)

    def __iter__(self):
        self.idx = 0
        return self

    def __next__(self):
        if self.idx == self.max_idx:
            raise StopIteration
        img = cv2.imread(self.file_names[self.idx], cv2.IMREAD_COLOR)
        if img.size == 0:
            raise IOError('Image {} cannot be read'.format(self.file_names[self.idx]))
        self.idx = self.idx + 1
        return img


class VideoReader(object):
    def __init__(self, file_name):
        self.file_name = file_name
        try:  # OpenCV needs int to read from webcam
            self.file_name = int(file_name)
        except ValueError:
            pass

    def __iter__(self):
        self.cap = cv2.VideoCapture(self.file_name)
        if not self.cap.isOpened():
            raise IOError('Video {} cannot be opened'.format(self.file_name))
        return self

    def __next__(self):
        was_read, img = self.cap.read()
        if not was_read:
            raise StopIteration
        return img


def infer_fast(net, img, net_input_height_size, stride, upsample_ratio, cpu,
               pad_value=(0, 0, 0), img_mean=np.array([128, 128, 128], np.float32), img_scale=np.float32(1/256)):
    height, width, _ = img.shape
    scale = net_input_height_size / height

    scaled_img = cv2.resize(img, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    scaled_img = normalize(scaled_img, img_mean, img_scale)
    min_dims = [net_input_height_size, max(scaled_img.shape[1], net_input_height_size)]
    padded_img, pad = pad_width(scaled_img, stride, pad_value, min_dims)

    tensor_img = torch.from_numpy(padded_img).permute(2, 0, 1).unsqueeze(0).float()
    if not cpu:
        tensor_img = tensor_img.cuda()

    stages_output = net(tensor_img)

    stage2_heatmaps = stages_output[-2]
    heatmaps = np.transpose(stage2_heatmaps.squeeze().cpu().data.numpy(), (1, 2, 0))
    heatmaps = cv2.resize(heatmaps, (0, 0), fx=upsample_ratio, fy=upsample_ratio, interpolation=cv2.INTER_CUBIC)

    stage2_pafs = stages_output[-1]
    pafs = np.transpose(stage2_pafs.squeeze().cpu().data.numpy(), (1, 2, 0))
    pafs = cv2.resize(pafs, (0, 0), fx=upsample_ratio, fy=upsample_ratio, interpolation=cv2.INTER_CUBIC)

    return heatmaps, pafs, scale, pad


def run_demo(net, image_provider, height_size, cpu, track, smooth):
    net = net.eval()
    unim = 1
    mo = move()
    ctm = 0
    if not cpu:
        print('cuda')
        net = net.cuda()

    stride = 8
    upsample_ratio = 4
    num_keypoints = Pose.num_kpts
    previous_poses = []
    delay = 1
    for img in image_provider:
        orig_img = img.copy()
        heatmaps, pafs, scale, pad = infer_fast(net, img, height_size, stride, upsample_ratio, cpu)

        total_keypoints_num = 0
        all_keypoints_by_type = []
        for kpt_idx in range(num_keypoints):  # 19th for bg
            total_keypoints_num += extract_keypoints(heatmaps[:, :, kpt_idx], all_keypoints_by_type, total_keypoints_num)

        pose_entries, all_keypoints = group_keypoints(all_keypoints_by_type, pafs)
        for kpt_id in range(all_keypoints.shape[0]):
            all_keypoints[kpt_id, 0] = (all_keypoints[kpt_id, 0] * stride / upsample_ratio - pad[1]) / scale
            all_keypoints[kpt_id, 1] = (all_keypoints[kpt_id, 1] * stride / upsample_ratio - pad[0]) / scale
        current_poses = []

        for n in range(len(pose_entries)):
            if len(pose_entries[n]) == 0:
                continue
            pose_keypoints = np.ones((num_keypoints, 2), dtype=np.int32) * -1
            for kpt_id in range(num_keypoints):
                if pose_entries[n][kpt_id] != -1.0:  # keypoint was found
                    pose_keypoints[kpt_id, 0] = int(all_keypoints[int(pose_entries[n][kpt_id]), 0])
                    pose_keypoints[kpt_id, 1] = int(all_keypoints[int(pose_entries[n][kpt_id]), 1])
            pose = Pose(pose_keypoints, pose_entries[n][18])
            current_poses.append(pose)

        if track:
            track_poses(previous_poses, current_poses, smooth=smooth)
            previous_poses = current_poses
        for pose in current_poses:
            pose.draw(img)
            # Px10,Py10 = pose.keypoints[0]  # 嘴
            xx,Py11 = pose.putoutkpt(5)   # left肩
            xx,Py12 = pose.putoutkpt(2)  # right肩
            Px15,Py15 = pose.putoutkpt(7)  # right 手腕y
            Px16,Py16 = pose.putoutkpt(4)  # left 手腕y
            # Px15 = results.pose_landmarks.landmark[15].x  # right 手腕x
            # Px16 = results.pose_landmarks.landmark[16].x  # left 手腕x
            xx,Py24 = pose.putoutkpt(11)  # left 腰6+6
            xx,Py26 = pose.putoutkpt(12)# left 膝盖
            xx,Py23 = pose.putoutkpt(8)  # right 腰
            xx,Py25 = pose.putoutkpt(9) # right 膝盖
            # print(Px15-Px16)
            if ctm == 0:
                if abs(Px15 - Px16) <=18:
                    t1 = Thread(target=mo.up())
                    t1.start()
                    ctm = 1
                elif Py16 >= (Py24 + Py26) / 2 or Py15 >= (Py25 + Py23) / 2:
                    t2 = Thread(target=mo.down())
                    t2.start()
                    ctm = 2
                    # print(abs(Px15-Px16))
                elif Py15 <= Py12:
                    t3 = Thread(target=mo.right())
                    t3.start()
                    ctm = 3
                elif Py16 <= Py11:
                    t4 = Thread(target=mo.left())
                    t4.start()
                    ctm = 4
            elif ctm == 1:
                if abs(Px15 - Px16) > 0.09:
                    ctm = 0
                    continue
            elif ctm == 2:
                if Py16 < (Py24 + Py26) / 2 and Py15 < (Py25 + Py23) / 2:
                    ctm = 0
                    continue
            elif ctm == 3:
                if Py15 > Py12:
                    ctm = 0
                    continue
            elif ctm == 4:
                if Py16 > Py11:
                    ctm = 0
                    continue
        img = cv2.addWeighted(orig_img, 0.6, img, 0.4, 0)
        for pose in current_poses:
            cv2.rectangle(img, (pose.bbox[0], pose.bbox[1]),
                          (pose.bbox[0] + pose.bbox[2], pose.bbox[1] + pose.bbox[3]), (0, 255, 0))
            if track:
                cv2.putText(img, 'id: {}'.format(pose.id), (pose.bbox[0], pose.bbox[1] - 16),
                            cv2.FONT_HERSHEY_COMPLEX, 0.5, (0, 0, 255))
        # cv2.setWindowProperty('Lightweight Human Pose Estimation Python Demo', cv2.WND_PROP_TOPMOST, 1)
        cv2.imshow('Lightweight Human Pose Estimation Python Demo', img)
        key = cv2.waitKey(delay)

        if key == 27:  # esc
            return
        elif key == 117:  # 'p'
            if delay == 1:
                delay = 0
            else:
                delay = 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='''Lightweight human pose estimation python demo.
                       This is just for quick results preview.
                       Please, consider c++ demo for the best performance.''')
    parser.add_argument('--checkpoint-path', type=str,default='checkpoint_iter_370000.pth', required=True, help='path to the checkpoint')
    parser.add_argument('--height-size', type=int, default=256, help='network input layer height size')
    parser.add_argument('--video', type=str, default='0', help='path to video file or camera id')
    parser.add_argument('--images', nargs='+', default='', help='path to input image(s)')
    parser.add_argument('--cpu', action='store_true', help='run network inference on cpu')
    parser.add_argument('--track', type=int, default=1, help='track pose id in video')
    parser.add_argument('--smooth', type=int, default=1, help='smooth pose keypoints')
    args = parser.parse_args()

    if args.video == '' and args.images == '':
        raise ValueError('Either --video or --image has to be provided')

    net = PoseEstimationWithMobileNet()
    checkpoint = torch.load(args.checkpoint_path, map_location='cpu')
    load_state(net, checkpoint)

    frame_provider = ImageReader(args.images)
    if args.video != '':
        frame_provider = VideoReader(args.video)
    else:
        args.track = 0

    run_demo(net, frame_provider, args.height_size, args.cpu, args.track, args.smooth)
