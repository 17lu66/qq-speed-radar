set -euo pipefail
python -m pip install -r requirements.txt
if [ ! -f .radar-v9 ]; then
  python scripts/install_v8.py /tmp/old.json
  touch .radar-v9
else
  cp site/data.json /tmp/pre-update.json
  if ! timeout 1100 python scripts/update.py; then
    cp /tmp/pre-update.json site/data.json
    echo "::warning::Legacy update failed. Previous data restored."
  fi
fi
python -m unittest discover -s scripts -p 'test_*.py'
node --check site/radar.js
timeout 150 python scripts/sina.py || echo "::warning::Sina verification unavailable"
timeout 300 python scripts/repair.py || echo "::warning::Repair queue unavailable"
python scripts/publish.py --refresh --check
python scripts/accept.py
git config user.name radar-pages
git config user.email radar-pages@users.noreply.github.com
git add site scripts/*.py scripts/release.sh requirements.txt .radar-v9 review.json queue.json repair.json traits.json ios-sync
if ! git diff --cached --quiet; then
  git commit -m 'Refresh verified mobile catalog and logs'
  for i in 1 2 3; do
    if git push origin HEAD:main; then exit 0; fi
    git pull --rebase origin main || { git rebase --abort || true; exit 1; }
    python scripts/accept.py
    sleep 5
  done
  exit 1
fi
