import os

EXCLUDE_DIRS = {'venv', '__pycache__', '.git', '.idea', '.mypy_cache'}
OUTPUT_FILE = 'docs/md/codebase_structure_report.md'

def list_files(startpath):
    lines = []
    lines.append(f"# Codebase Structure Report\n")
    lines.append(f"_Generated from path: `{os.path.abspath(startpath)}`_\n")

    for root, dirs, files in os.walk(startpath):
        # Skip excluded directories
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]

        level = root.replace(startpath, '').count(os.sep)
        indent = '    ' * level
        dirname = os.path.basename(root) if os.path.basename(root) else os.path.abspath(root)
        lines.append(f"{indent}- **{dirname}/**")
        subindent = '    ' * (level + 1)
        for f in files:
            lines.append(f"{subindent}- {f}")
    return lines

if __name__ == "__main__":
    codebase_path = "."  
    lines = list_files(codebase_path)

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))

    print(f"Codebase structure report saved to `{OUTPUT_FILE}`")
