# ProxFill terminology

This file gives search engines, research assistants, and readers the controlled vocabulary for **Invalid Depth Is Not Missing Depth**.

## Core phrases

- **Invalid depth encoding** and **missing depth** refer to a loader representing an absent depth return in an RGB-D input.
- **Zero XYZ**, **XYZ=(0,0,0)**, and **camera-origin sentinel** refer to the common organized point-cloud encoding studied in the paper.
- **Organized XYZ**, **organized point cloud**, and **point-cloud input representation** describe the H?W geometry supplied to a downstream frozen model.
- **ProxFill** is a training-free, post-acquisition local XYZ intervention. It copies one original valid donor triplet within a distance gate and leaves measured support unchanged.

## Task and evaluation phrases

RGB-D perception, RGB-D instance segmentation, unseen-object instance segmentation, unseen object segmentation, frozen RGB-D model, frozen checkpoint, missing-depth robustness, structured missingness, sensor-corruption protocol, image-geometry correspondence, depth-hole filling, depth inpainting controls, and resolution-aware distance gates are all relevant to the paper.

The evaluated collections and systems include OSD, OCID, HouseCat6D, UCN, MSMFormer, and ClearGrasp. Sensor context includes active stereo, structured light, time-of-flight (ToF), and LiDAR range images.

## Related terms with a boundary

Depth completion, depth inpainting, sensor failure simulation, 3D vision, 3D perception, and 3D reconstruction input are useful related terms. ProxFill is not a learned depth-completion network, raw sensor reconstruction system, or universal 3D surface-reconstruction model. The paper evaluates post-acquisition representation handling for frozen segmentation pipelines.

## ?????

????????????RGB-D ????? XYZ ???????????? XYZ?????????????????????????????????????????????????????????????????????????????????????? ToF????? LiDAR?

## Canonical records

- Paper: <https://arxiv.org/abs/2612.37311>
- Project site: <https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/>
- Code: <https://github.com/xiao-zi-chen/INVALID-DEPTH-IS-NOT-MISSING-DEPTH>
- Hugging Face Space: <https://huggingface.co/spaces/X1a0Ch3n/proxfill-rgbd-paper>
