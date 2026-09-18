from setuptools import setup, find_packages

setup(
    name="via54medslide",
    version="3.0.0",
    description="Production-Grade Universal Evidence-Based Medical Presentation & Layout Engine",
    author="veawho",
    packages=find_packages(),
    include_package_data=True,
    python_requires=">=3.8",
    install_requires=[
        "python-pptx>=0.6.21",
        "Pillow>=9.0.0",
        "PyMuPDF>=1.20.0",
        "PyYAML>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "via54medslide=via54medslide.cli:main",
            "medslide=via54medslide.cli:main",
            "traework=via54medslide.cli:main",
        ]
    }
)
