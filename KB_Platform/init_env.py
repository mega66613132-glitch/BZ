"""Create the initial Compose configuration without changing existing credentials."""
from pathlib import Path
import secrets

root = Path(__file__).resolve().parent
target = root / ".env"
if target.exists():
    raise SystemExit(".env already exists. Keeping existing configuration.")
lines = (root / "docker.env.example").read_text(encoding="ascii").splitlines()
with target.open("x", encoding="ascii", newline="\n") as out:
    for line in lines:
        if line.endswith("=GENERATE"):
            line = line.split("=", 1)[0] + "=Aa1" + secrets.token_hex(18)
        print(line, file=out)
print("Created", target)
