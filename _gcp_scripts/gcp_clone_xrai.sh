#!/bin/bash

# this file lives on the GCP server at /opt/XRAI. Must be run as root
set -e

mkdir -p /opt/XRAI
cd /opt/XRAI
PROJECT_DIR="/opt/XRAI/xrai_clone_$(date +%Y%m%d_%H%M%S)"
git clone "$REPO_URL" "$PROJECT_DIR"
cd "$PROJECT_DIR"

echo "Activating python venv"
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
chmod +x "$PROJECT_DIR/setup.sh"
$PROJECT_DIR/setup.sh

echo "Copying env file"
cd ..
cp /opt/XRAI/xrai_env.env "$PROJECT_DIR/.env"

echo "Updating symbolic link..."
ln -sfn "$PROJECT_DIR" "/opt/XRAI/xrai_dir"
echo "Symlink updated: xrai_dir -> $PROJECT_DIR"

# Delete old deployments (we keep the 4 most recent)
echo "Deleting deployments that are >4 deployments ago..."
cd /opt/XRAI
ls -dt xrai_clone_* | tail -n +4 | while read dir; do
  if [ -n "$dir" ] && [[ "$dir" == xrai_clone_* ]]; then
    echo "Deleting old deployment: $dir"
    rm -rf "/opt/XRAI/$dir"
  fi
done

systemctl restart xrai.service