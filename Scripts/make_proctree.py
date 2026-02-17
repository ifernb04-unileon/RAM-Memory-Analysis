import re
from pathlib import Path

data = Path("arboldmp.txt").read_text(errors="ignore")

# Captura: PROCESS <addr> ... Cid: <pid> ... ParentCid: <ppid> ... Image: <name>
pat = re.compile(
    r"^PROCESS\s+([0-9a-fA-F`]+)\s*\n"
    r"\s*SessionId:.*?Cid:\s*([0-9a-fA-F]+).*?ParentCid:\s*([0-9a-fA-F]+).*?\n"
    r"(?:.*\n)*?\s*Image:\s*([^\s]+)",
    re.MULTILINE
)

matches = pat.findall(data)

procs = {}
for addr, pid_hex, ppid_hex, name in matches:
    pid = int(pid_hex, 16)
    ppid = int(ppid_hex, 16)
    if pid not in procs:  # dedup por PID
        procs[pid] = {"ppid": ppid, "name": name}

dot = []
dot.append('digraph Procs {')
dot.append('  rankdir="TB";')
dot.append('  node [shape=box, fontsize=10];')
dot.append('  "0" [label="(root)\\nPID 0", shape=oval];')

for pid, info in sorted(procs.items()):
    label = f"{info['name']}\\nPID {pid}"
    dot.append(f'  "{pid}" [label="{label}"];')

for pid, info in sorted(procs.items()):
    ppid = info["ppid"]
    if ppid == 0 or ppid not in procs:
        dot.append(f'  "0" -> "{pid}";')
    else:
        dot.append(f'  "{ppid}" -> "{pid}";')

dot.append('}')

Path("proctree.dot").write_text("\n".join(dot))
print("[OK] Generado proctree.dot con", len(procs), "procesos")
