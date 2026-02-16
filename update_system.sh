#!/bin/bash

# Energy Monitor Update Script (v1.4.1)
# Automates backup, git pull, docker rebuild and DB migrations.

set -e

echo "🚀 Starting Energy Monitor update process..."

# 1. Create backup
echo "📦 Step 1/4: Creating database backup (with rotation)..."
mkdir -p backups
python3 scripts/backup_db.py
echo "✅ Backup process completed."

# 2. Pull latest changes
echo "git Step 2/4: Pulling latest changes from repository..."
git pull

# 3. Rebuild and restart containers
echo "🐳 Step 3/4: Rebuilding Docker containers..."
docker compose up -d --build

# Wait for DB to be ready
echo "⏳ Waiting for database to start..."
sleep 5

# 4. Apply Database Migrations (Schema updates)
echo "🐘 Step 4/4: Applying database schema migrations..."

# Add missing columns to meters_config (v1.3.7 updates)
docker exec -it energy_timescaledb psql -U energy -d energy_monitor -c "ALTER TABLE meters_config ADD COLUMN IF NOT EXISTS last_seen TIMESTAMPTZ;"
docker exec -it energy_timescaledb psql -U energy -d energy_monitor -c "ALTER TABLE meters_config ADD COLUMN IF NOT EXISTS last_error TEXT;"

# Run the full init script to ensure system_events table and new policies exist
# The script uses 'IF NOT EXISTS' so it won't damage existing data.
docker exec -it energy_timescaledb psql -U energy -d energy_monitor -f /docker-entrypoint-initdb.d/01-init.sql

echo "✨ Update complete! System is running version 1.4.1"
echo "🔗 Dashboard available at http://localhost:5173"
