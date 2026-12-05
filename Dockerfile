# Pristine Ubuntu 22.04 with ROS 2 Humble Desktop Full
FROM osrf/ros:humble-desktop-full

# Avoid interactive prompts during apt installs
ENV DEBIAN_FRONTEND=noninteractive

# Install Gazebo 11, ROS-Gazebo bridges, and essential tools
RUN apt-get update && apt-get install -y \
    gazebo \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-cv-bridge \
    ros-humble-image-transport \
    ros-humble-joint-state-publisher \
    ros-humble-robot-state-publisher \
    ros-humble-xacro \
    python3-pip \
    python3-opencv \
    mesa-utils \
    && rm -rf /var/lib/apt/lists/*

# Automatically source ROS 2 on every bash shell
RUN echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc

# Set working directory inside container
WORKDIR /root/aegis_ws
