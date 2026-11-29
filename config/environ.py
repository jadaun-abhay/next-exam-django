from pathlib import Path

from environ import Env

ROOT_DIR = Path(__file__).resolve().parent.parent

env = Env(DEBUG=(bool, False))


Env.read_env(ROOT_DIR / ".env")
