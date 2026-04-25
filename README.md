# Lightweight Pose Estimation - Custom Version

🧍 Real-time 2D Multi-Person Pose Estimation with Custom Modifications

## ⚠️ Original Project Notice

This is a **modified fork** of the original project:
- **Original Repository**: [Daniil-Osokin/lightweight-human-pose-estimation.pytorch](https://github.com/Daniil-Osokin/lightweight-human-pose-estimation.pytorch)
- **Original Author**: Daniil Osokin
- **Paper**: [Real-time 2D Multi-Person Pose Estimation on CPU: Lightweight OpenPose](https://arxiv.org/pdf/1811.12004.pdf)

## Overview

This repository contains the Lightweight OpenPose implementation with custom modifications and extensions, including MediaPipe integration and custom demo scripts.

## 🆕 Custom Modifications

### Added Files
| File | Description | Date Added |
|------|-------------|------------|
| `mediapipe_dremmanuel2.py` | MediaPipe integration for enhanced pose estimation | 2023-10-01 |
| `demo.py` | Custom demo script with improved visualization | 2024-03-17 |

### Modifications Summary
- **MediaPipe Integration**: Added MediaPipe pose detection capabilities
- **Enhanced Demo**: Improved visualization and real-time processing
- **Custom Checkpoints**: Added pre-trained models for specific use cases

## Original Project Features

- Real-time multi-person pose estimation on CPU
- 18 keypoints detection (ears, eyes, nose, neck, shoulders, elbows, wrists, hips, knees, ankles)
- 40% AP on COCO 2017 Keypoint Detection validation set
- Lightweight architecture optimized for CPU inference

## Project Structure

```
lightweight-pose-estimation/
├── models/                    # Neural network models
├── modules/                   # Network modules
├── datasets/                  # Dataset utilities
├── data/                      # Data processing
├── scripts/                   # Training & conversion scripts
├── checkpoint_iter_370000.pth # Pre-trained model (88MB)
│
├── demo.py                    # 【CUSTOM】Enhanced demo script
├── mediapipe_dremmanuel2.py   # 【CUSTOM】MediaPipe integration
├── train.py                   # Training script (original)
├── val.py                     # Validation script (original)
├── README.md                  # This file (updated)
└── requirements.txt           # Dependencies
```

## Requirements

- Ubuntu 16.04+ / Windows 10/11
- Python 3.6+
- PyTorch 0.4.1+ (tested with 1.x)
- OpenCV
- MediaPipe (for custom features)

## Installation

```bash
# Install base requirements
pip install -r requirements.txt

# Install MediaPipe for custom features
pip install mediapipe

# Install PyTorch (if not installed)
pip install torch torchvision
```

## Usage

### Original Demo

```bash
# Run from webcam
python demo.py --checkpoint-path checkpoint_iter_370000.pth --video 0

# Run from video file
python demo.py --checkpoint-path checkpoint_iter_370000.pth --video input.mp4
```

### Custom MediaPipe Demo

```bash
# Run MediaPipe-enhanced pose estimation
python mediapipe_dremmanuel2.py --input video.mp4
```

### Training

```bash
# Download COCO dataset and prepare labels
python scripts/prepare_train_labels.py --labels <COCO_HOME>/annotations/person_keypoints_train2017.json

# Train from MobileNet weights
python train.py --train-images-folder <COCO_HOME>/train2017/ \
                --prepared-train-labels prepared_train_annotation.pkl \
                --val-labels val_subset.json \
                --val-images-folder <COCO_HOME>/val2017/ \
                --checkpoint-path mobilenet_sgd_68.848.pth.tar \
                --from-mobilenet
```

## Performance

| Method | Time (320x240) | FPS | AP (COCO) |
|--------|----------------|-----|-----------|
| CPU (Single-thread) | 13.09ms | 76.39 | ~38% |
| CPU (Multi-thread) | 1.82ms | 550.54 | ~38% |

## Pre-trained Models

- **checkpoint_iter_370000.pth** (88MB) - 40% AP on COCO validation set
- Download: [Google Drive](https://download.01.org/opencv/openvino_training_extensions/models/human_pose_estimation/checkpoint_iter_370000.pth)

## Project Info

- **Original Project Time**: 2018-2021
- **Custom Modifications**: 2023-2024
- **Original Author**: Daniil Osokin
- **Custom Modifications**: Personal enhancements
- **Language**: Python
- **Category**: Computer Vision / Pose Estimation

## Citation

If you use the original code in your research, please cite:

```bibtex
@inproceedings{osokin2018lightweight_openpose,
    author={Osokin, Daniil},
    title={Real-time 2D Multi-Person Pose Estimation on CPU: Lightweight OpenPose},
    booktitle={arXiv preprint arXiv:1811.12004},
    year={2018}
}
```

## License

Original project: [MIT License](LICENSE)

Custom modifications are provided under the same license.

## Links

- **Original Paper**: [arXiv:1811.12004](https://arxiv.org/pdf/1811.12004.pdf)
- **Original GitHub**: [Daniil-Osokin/lightweight-human-pose-estimation.pytorch](https://github.com/Daniil-Osokin/lightweight-human-pose-estimation.pytorch)
- **OpenVINO Version**: [Open Model Zoo](https://github.com/openvinotoolkit/open_model_zoo)

## Contact

For questions about the original project, please refer to the original repository.
For custom modifications, please open an issue.