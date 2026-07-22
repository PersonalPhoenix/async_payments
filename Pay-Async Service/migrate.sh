#!/bin/sh

set -e

# Help helper
show_help() {
  echo "Usage: ./migrate.sh [upgrade|downgrade|current|history] [revision]"
  echo
  echo "Actions:"
  echo "  upgrade <revision>   - Run migrations up to target revision (e.g. 'head', '+1', '+2', or revision hash)"
  echo "  downgrade <revision> - Rollback migrations to target revision (e.g. '-1', or revision hash)"
  echo "  current              - Show the current database migration revision status"
  echo "  history              - Show full history of migrations in the project"
  echo
  echo "Examples:"
  echo "  ./migrate.sh upgrade head     # Apply all pending migrations"
  echo "  ./migrate.sh upgrade +1       # Apply exactly 1 migration forward"
  echo "  ./migrate.sh downgrade -1     # Rollback exactly 1 migration"
  echo "  ./migrate.sh current          # Check what migration is currently active"
}

# Check argument length
if [ $# -lt 1 ]; then
  show_help
  exit 1
fi

ACTION=$1
TARGET=${2:-""}

case "$ACTION" in
  upgrade|downgrade)
    if [ -z "$TARGET" ]; then
      echo "Error: Action '$ACTION' requires a target revision (e.g., 'head', '+1', '-1', or revision hash)."
      echo
      show_help
      exit 1
    fi
    echo "Executing database migration action: $ACTION -> $TARGET"
    exec alembic "$ACTION" "$TARGET"
    ;;
  current|history)
    echo "Executing database migration action: $ACTION"
    exec alembic "$ACTION"
    ;;
  help|-h|--help)
    show_help
    exit 0
    ;;
  *)
    echo "Error: Unknown migration action '$ACTION'."
    echo
    show_help
    exit 1
    ;;
esac
