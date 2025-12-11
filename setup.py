from setuptools import setup, find_packages

setup(
    name="roback",
    version="0.0.3",
    packages=["roback", "roback.database"],
    package_dir={"roback": "roback"},
    install_requires=[],
    author="Kris Kokomoor",
    author_email="kris.kokomoor@gmail.com",
    description="A backend for Roku (and other?) apps to hit to display images.",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/ctgator/roback",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
        python_requires='>=3.10',
)
