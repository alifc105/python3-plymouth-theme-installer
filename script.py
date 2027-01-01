#!/usr/bin/env python3
"""Python3 Plymouth Theme Installer (Ubuntu and derivatives)."""

import glob
import os
import subprocess
import time

try:
    from colorama import Fore, Style, init as colorama_init

    colorama_init()
    RED = Fore.RED
    GREEN = Fore.GREEN
    RESET = Style.RESET_ALL
except ImportError:
    RED = "\033[31m"
    GREEN = "\033[32m"
    RESET = "\033[0m"

THEMES_DIR = "/usr/share/plymouth/themes"


def clear_screen() -> None:
    os.system("clear")


def menu() -> None:
    print("\nMenu:")
    print("1. Copy a Plymouth theme to /usr/share/plymouth/themes")
    print("2. Register a Plymouth theme in default.plymouth")
    print("3. Change the currently applied Plymouth theme")
    print("4. List available themes in /usr/share/plymouth/themes")
    print("5. Reboot")
    print("6. Exit")
    print("?. Print this menu")


def copy_theme() -> None:
    new_theme = input("\nTheme directory path: ").strip()
    if not new_theme or not os.path.isdir(new_theme):
        print(f"{RED}Directory not found: {new_theme}{RESET}")
        return

    res = subprocess.run(["sudo", "cp", "-r", new_theme, f"{THEMES_DIR}/"])
    if res.returncode == 0:
        print(f"{GREEN}Done.{RESET}")
        print("Type 2 to register the theme in default.plymouth.")
    else:
        print(f"{RED}Failed to copy theme.{RESET}")


def register_theme() -> None:
    theme_name = input("\nTheme folder name inside /usr/share/plymouth/themes: ").strip()
    if not theme_name or "/" in theme_name or theme_name in (".", ".."):
        print(f"{RED}Invalid theme folder name.{RESET}")
        return

    matches = sorted(glob.glob(os.path.join(THEMES_DIR, theme_name, "*.plymouth")))
    if not matches:
        print(f"{RED}No .plymouth file found for '{theme_name}'.{RESET}")
        return

    plymouth_file = matches[0]
    print(f"Found: {plymouth_file}")
    res = subprocess.run(
        [
            "sudo",
            "update-alternatives",
            "--install",
            os.path.join(THEMES_DIR, "default.plymouth"),
            "default.plymouth",
            plymouth_file,
            "100",
        ]
    )
    if res.returncode == 0:
        print(f"{GREEN}Done.{RESET}")
        print("Type 3 to apply the theme at boot.")
    else:
        print(f"{RED}Failed to register theme.{RESET}")


def apply_theme() -> None:
    clear_screen()
    print("List of available themes:")
    res1 = subprocess.run(["sudo", "update-alternatives", "--config", "default.plymouth"])
    if res1.returncode != 0:
        print(f"{RED}Theme selection canceled or failed.{RESET}")
        return

    res2 = subprocess.run(["sudo", "update-initramfs", "-u", "-k", "all"])
    if res2.returncode == 0:
        print(f"{GREEN}Theme applied.{RESET}")
        print("Type 5 to reboot.")
    else:
        print(f"{RED}Failed to update initramfs.{RESET}")


def list_themes() -> None:
    print(f"\nList of themes in {THEMES_DIR}:\n")
    if not os.path.isdir(THEMES_DIR):
        print(f"{RED}Directory not found: {THEMES_DIR}{RESET}")
        return

    entries = sorted(os.listdir(THEMES_DIR))
    for entry in entries:
        print(f"{RED}{entry}{RESET}")


def main() -> None:
    clear_screen()
    print("Python3 Plymouth Theme Installer")
    print("Version: v1.7")
    menu()

    while True:
        choice = input("\nType ? for help: ").strip()
        if choice == "1":
            copy_theme()
        elif choice == "2":
            register_theme()
        elif choice == "3":
            apply_theme()
        elif choice == "4":
            list_themes()
        elif choice == "5":
            confirm = input("Reboot now? (y/N): ").strip().lower()
            if confirm == "y":
                print("Rebooting...")
                subprocess.run(["sudo", "systemctl", "reboot"])
        elif choice == "6":
            time.sleep(0.5)
            print("Thank you for using this tool.")
            break
        elif choice == "?":
            menu()
        else:
            print(f"{RED}Your input is invalid!{RESET}")


if __name__ == "__main__":
    main()
