from setuptools import find_packages, setup

package_name = "bag_anomaly_digest"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["tests"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", ["launch/digest.launch.py"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Portfolio Maintainer",
    maintainer_email="maintainer@example.com",
    description="Offline and live anomaly digest for rosbag2 telemetry.",
    license="MIT",
    entry_points={
        "console_scripts": [
            "bag_anomaly_digest = bag_anomaly_digest.cli:main",
            "bag_anomaly_digest_node = bag_anomaly_digest.summarizer_node:main",
        ],
    },
)
