from setuptools import find_packages, setup

with open("requirements.txt") as f:
    reqs = [line.split("#")[0].strip() for line in f if line.split("#")[0].strip()]

setup(
    name="python-service",
    version="1.0.0",
    packages=find_packages(),
    install_requires=reqs,
)
