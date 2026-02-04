from setuptools import setup, find_packages

setup(
    name="equity-quant",
    version="0.1.0",
    description="股票交易策略回测系统",
    author="",
    author_email="",
    url="",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "Flask",
        "pandas",
        "numpy",
        "matplotlib",
        "TA-Lib",
        "tushare",
        "requests",
        "websocket-client"
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.8',
)