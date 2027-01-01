"""Finds links and page names that lead nowhere, in every file that git follows or would add. Run it from the repository."""
import os
import re
import subprocess
import sys

os.chdir(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip())
listed = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], capture_output=True, text=True, check=True)
files = [f for f in listed.stdout.split("\0") if os.path.isfile(f)]


def read(file):
    try:
        with open(file, encoding="utf-8") as opened:
            return opened.read()
    except UnicodeDecodeError:
        return ""  # an image, a font...


def without_code(text):
    return re.sub(r"^( *)```.*?^ *```", "", text, flags=re.M | re.S)


def anchors(file):
    """The names that GitHub gives to the titles of a page."""
    found = set()
    for title in re.findall(r"^#+ +(.+?) *#*$", without_code(read(file)), re.M):
        title = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title)
        name = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        number, unique = 0, name
        while unique in found:
            number += 1
            unique = f"{name}-{number}"
        found.add(unique)
    return found


wrong = []
for file in files:
    text = read(file)
    if file.endswith(".md"):
        for link in re.findall(r"""\]\((?:<([^>\n]+)>|([^)\s]+))(?:\s+"[^"\n]*")?\)""", re.sub(r"`[^`\n]*`", "", without_code(text))):
            link = link[0] or link[1]
            path, _, anchor = link.partition("#")
            if re.match(r"[a-z]+:", path):
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(file), path)) if path else file
            if not os.path.exists(target):
                wrong.append(f"{file}: {link} does not exist")
            elif anchor and target.endswith(".md") and anchor not in anchors(target):
                wrong.append(f"{file}: {link} has no such title")
    for name in set(re.findall(r"(?<![\w/.-])(?:\.\./)*(docs/[\w/-]+\.md)", text)):
        if not os.path.exists(name):
            wrong.append(f"{file}: names {name}, which does not exist")

print("\n".join([*wrong, f"{len(files)} files read, {len(wrong)} to correct"]))
sys.exit(bool(wrong))
