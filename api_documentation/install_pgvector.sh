#!/bin/bash
set -e

echo "=== Installing pgvector for PostgreSQL 14 ==="

echo "Step 1: Installing prerequisites..."
sudo apt update
sudo apt install -y git build-essential postgresql-server-dev-14

echo "Step 2: Cloning pgvector repository..."
cd /tmp
rm -rf pgvector
git clone --branch v0.7.0 https://github.com/pgvector/pgvector.git
cd pgvector

echo "Step 3: Building pgvector..."
make clean
make

echo "Step 4: Installing pgvector..."
sudo make install

echo "Step 5: Enabling vector extension in chatbot_db database..."
sudo -u postgres psql -d chatbot_db -c "CREATE EXTENSION IF NOT EXISTS vector;"

echo "Step 6: Verifying installation..."
sudo -u postgres psql -d chatbot_db -c "\dx vector"

echo ""
echo "=== pgvector installation complete! ==="
echo ""
echo "Now run: cd /home/dev/project/assesment/DaChatbot && source .venv/bin/activate && python manage.py migrate"
