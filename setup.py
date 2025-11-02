from setuptools import setup, find_packages

setup(
    name="panda_werewolf",
    version="1.0.0",
    description="AI狼人杀游戏系统",
    packages=find_packages(),
    install_requires=[
        "panda-common",
        "panda-llm",
    ],
    python_requires=">=3.8",
)

