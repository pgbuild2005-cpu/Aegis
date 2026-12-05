#!/bin/bash
# 1. Allow local GUI access
xhost +local:root > /dev/null 2>&1

# 2. Run container with GUI + Intel GPU acceleration + shared workspace
docker run -it --rm \
    --name aegis_simulation \
    --net=host \
    --ipc=host \
    -e DISPLAY=$DISPLAY \
    -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
    --device=/dev/dri:/dev/dri \
    -v ~/aegis_ws:/root/aegis_ws \
    aegis_sim:latest \
    bash
