"""
prepare.py — Run from src/app/ before terraform apply.

What it does:
  1. Deletes any old lambda_function/ folder
  2. Creates a fresh lambda_function/ directory
  3. Copies the app package (all Python source) into lambda_function/app/
  4. Copies pip dependencies from dependencies/ into lambda_function/

The result is a flat structure that Lambda can import as:
  app.handler.handler  (matches handler = "app.handler.handler" in Terraform)

Mirrors the same prepare.py pattern used in other services.
"""

import os
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LAMBDA_DIR = os.path.join(BASE_DIR, "lambda_function")
DEPS_DIR = os.path.join(BASE_DIR, "dependencies")

# Folders and files that are part of the app package
APP_DIRS = ["core", "models", "router", "schemas", "service", "utils"]
APP_FILES = ["handler.py", "__init__.py"]


def clean_and_create():
    if os.path.exists(LAMBDA_DIR):
        shutil.rmtree(LAMBDA_DIR)
        print(f"Deleted old {LAMBDA_DIR}")
    os.makedirs(LAMBDA_DIR)
    print(f"Created {LAMBDA_DIR}")


def copy_app_source():
    """Copy the app package into lambda_function/app/"""
    app_dest = os.path.join(LAMBDA_DIR, "app")
    os.makedirs(app_dest)

    for folder in APP_DIRS:
        src = os.path.join(BASE_DIR, folder)
        dst = os.path.join(app_dest, folder)
        if os.path.exists(src):
            shutil.copytree(src, dst)
            print(f"Copied {folder}/ -> lambda_function/app/{folder}/")

    for file in APP_FILES:
        src = os.path.join(BASE_DIR, file)
        dst = os.path.join(app_dest, file)
        if os.path.exists(src):
            shutil.copy2(src, dst)
            print(f"Copied {file} -> lambda_function/app/{file}")


def copy_dependencies():
    """Copy pip dependencies into lambda_function/ (alongside the app package)"""
    if not os.path.exists(DEPS_DIR):
        print("No dependencies/ folder found — skipping")
        return

    for item in os.listdir(DEPS_DIR):
        src = os.path.join(DEPS_DIR, item)
        dst = os.path.join(LAMBDA_DIR, item)
        if os.path.isdir(src):
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)

    print(f"Copied dependencies into lambda_function/")


if __name__ == "__main__":
    print("=== Preparing lambda_function folder ===")
    clean_and_create()
    copy_app_source()
    copy_dependencies()
    print("=== Done ===")
