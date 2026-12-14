#!/bin/bash
set -euo pipefail
# Avoid accidental writes to the system disk when removable storage disappears.
test -d /storage
test ! -L /storage/frigate-nvr
mkdir -p /storage/frigate-nvr
probe=$(mktemp /storage/frigate-nvr/.check-XXXXXX)
rm -- "$probe"
ln -sfnT /storage/frigate-nvr /media/frigate
if [ ! -e /config/config.yml ] && [ ! -e /config/config.yaml ]; then
  cp /startos-assets/default.yml /config/config.yml.new
  chmod 600 /config/config.yml.new
  mv /config/config.yml.new /config/config.yml
fi

# Frigate v0.18.4 prints its generated admin password on first start and reset.
# Keep Frigate's generator and hashing, divert just those two lines to a private file.
python3 - <<'PY'
from pathlib import Path
app = Path("/opt/frigate/frigate/app.py")
old = 'logger.info(f"***    Password: {password}   ***")'
new = 'from startos_password import save_password; save_password(password)'
text = app.read_text()
if text.count(old) == 2:
    app.write_text(text.replace(old, new))
elif text.count(new) != 2 or old in text:
    raise SystemExit("Unexpected Frigate login initialization")
PY
export PYTHONPATH="/startos-assets${PYTHONPATH:+:$PYTHONPATH}"
python3 /startos-assets/install_limits.py
exec /init
