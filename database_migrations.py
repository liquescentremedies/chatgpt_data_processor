#!/usr/bin/env python3
"""
Database Migration Utility for ChatGPT Data Processor

This module provides database migration capabilities to safely evolve
the database schema over time.
"""

import os
import sqlite3
import logging
import json
import datetime
import re
from typing import List, Dict, Any, Optional, Tuple, Callable, Union

# Try to import from utilities
try:
    from database_utils import get_db_connection, execute_query, backup_database
    from logging_utils import get_logger
    logger = get_logger("db_migrations")
except ImportError:
    # Fallback to standard configuration
    logger = logging.getLogger("db_migrations")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    # Fallback database functions
    def get_db_connection(db_path: str) -> sqlite3.Connection:
        """Get database connection."""
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def execute_query(db_path: str, query: str, parameters: tuple = ()):
        """Execute a database query."""
        conn = get_db_connection(db_path)
        try:
            result = conn.execute(query, parameters).fetchall()
            conn.commit()
            return result
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def backup_database(source_db_path: str, backup_path: str) -> bool:
        """Create a backup of the database."""
        try:
            # Ensure backup directory exists
            backup_dir = os.path.dirname(backup_path)
            if backup_dir and not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
                
            # Connect to source database
            source_conn = sqlite3.connect(source_db_path)
            
            # Connect to backup database
            backup_conn = sqlite3.connect(backup_path)
            
            # Copy data to backup
            source_conn.backup(backup_conn)
            
            # Close connections
            source_conn.close()
            backup_conn.close()
            
            return True
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            return False

class Migration:
    """Represents a single database migration."""
    
    def __init__(
        self,
        version: str,
        description: str,
        up_sql: List[str] = None,
        down_sql: List[str] = None,
        up_func: Callable[[sqlite3.Connection], bool] = None,
        down_func: Callable[[sqlite3.Connection], bool] = None
    ):
        """
        Initialize a migration.
        
        Args:
            version: Migration version (e.g., "1.0.1")
            description: Migration description
            up_sql: List of SQL statements for upgrading
            down_sql: List of SQL statements for downgrading
            up_func: Function for complex upgrading logic
            down_func: Function for complex downgrading logic
        """
        self.version = version
        self.description = description
        self.up_sql = up_sql or []
        self.down_sql = down_sql or []
        self.up_func = up_func
        self.down_func = down_func
    
    def upgrade(self, conn: sqlite3.Connection) -> bool:
        """
        Execute upgrade migration.
        
        Args:
            conn: Database connection
            
        Returns:
            True if successful, False otherwise
        """
        logger.info(f"Upgrading to version {self.version}: {self.description}")
        
        try:
            # Execute SQL statements
            for sql in self.up_sql:
                conn.execute(sql)
            
            # Execute function if provided
            if self.up_func:
                if not self.up_func(conn):
                    logger.error(f"Migration function failed for version {self.version}")
                    return False
            
            return True
        except Exception as e:
            logger.error(f"Error executing upgrade migration {self.version}: {e}")
            return False
    
    def downgrade(self, conn: sqlite3.Connection) -> bool:
        """
        Execute downgrade migration.
        
        Args:
            conn: Database connection
            
        Returns:
            True if successful, False otherwise
        """
        logger.info(f"Downgrading from version {self.version}: {self.description}")
        
        try:
            # Execute SQL statements
            for sql in self.down_sql:
                conn.execute(sql)
            
            # Execute function if provided
            if self.down_func:
                if not self.down_func(conn):
                    logger.error(f"Migration function failed for version {self.version}")
                    return False
            
            return True
        except Exception as e:
            logger.error(f"Error executing downgrade migration {self.version}: {e}")
            return False


class MigrationManager:
    """Manages database migrations."""
    
    MIGRATIONS_TABLE = "schema_migrations"
    
    def __init__(self, db_path: str, migrations_dir: str = "migrations"):
        """
        Initialize the migration manager.
        
        Args:
            db_path: Path to the database file
            migrations_dir: Directory containing migration files
        """
        self.db_path = db_path
        self.migrations_dir = migrations_dir
        self.migrations: Dict[str, Migration] = {}
        
        # Ensure migrations directory exists
        if not os.path.exists(migrations_dir):
            os.makedirs(migrations_dir)
        
        # Create migrations table if it doesn't exist
        self._ensure_migrations_table()
    
    def _ensure_migrations_table(self) -> None:
        """Ensure the migrations table exists."""
        conn = None
        try:
            conn = get_db_connection(self.db_path)
            conn.execute(f"""
                CREATE TABLE IF NOT EXISTS {self.MIGRATIONS_TABLE} (
                    id INTEGER PRIMARY KEY,
                    version TEXT NOT NULL UNIQUE,
                    description TEXT NOT NULL,
                    applied_at TIMESTAMP NOT NULL,
                    execution_time REAL NOT NULL,
                    success INTEGER NOT NULL
                )
            """)
            conn.commit()
        except Exception as e:
            logger.error(f"Error creating migrations table: {e}")
            if conn:
                conn.rollback()
        finally:
            if conn:
                conn.close()
    
    def register_migration(self, migration: Migration) -> None:
        """
        Register a migration.
        
        Args:
            migration: Migration to register
        """
        self.migrations[migration.version] = migration
        logger.debug(f"Registered migration {migration.version}: {migration.description}")
    
    def load_migrations_from_directory(self) -> None:
        """Load migrations from the migrations directory."""
        if not os.path.exists(self.migrations_dir):
            logger.warning(f"Migrations directory does not exist: {self.migrations_dir}")
            return
        
        # Find all Python files in the migrations directory
        for filename in os.listdir(self.migrations_dir):
            if not filename.endswith('.py') or filename.startswith('_'):
                continue
            
            # Extract version from filename (e.g., 001_create_users.py -> 001)
            match = re.match(r'^(\d+)_.*\.py$', filename)
            if not match:
                logger.warning(f"Invalid migration filename format: {filename}")
                continue
            
            version = match.group(1)
            file_path = os.path.join(self.migrations_dir, filename)
            
            try:
                # Load migration from file
                migration = self._load_migration_from_file(file_path, version)
                if migration:
                    self.register_migration(migration)
            except Exception as e:
                logger.error(f"Error loading migration from {filename}: {e}")
    
    def _load_migration_from_file(self, file_path: str, version: str) -> Optional[Migration]:
        """
        Load a migration from a Python file.
        
        Args:
            file_path: Path to the migration file
            version: Migration version
            
        Returns:
            Loaded migration or None if failed
        """
        # Import the migration module
        import importlib.util
        spec = importlib.util.spec_from_file_location(f"migration_{version}", file_path)
        if not spec or not spec.loader:
            logger.error(f"Failed to load migration spec from {file_path}")
            return None
        
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Check for required attributes
        if not hasattr(module, 'description'):
            logger.error(f"Migration file {file_path} is missing 'description'")
            return None
        
        # Extract migration data
        description = module.description
        up_sql = getattr(module, 'up_sql', [])
        down_sql = getattr(module, 'down_sql', [])
        up_func = getattr(module, 'up', None)
        down_func = getattr(module, 'down', None)
        
        # Create and return migration
        return Migration(
            version=version,
            description=description,
            up_sql=up_sql,
            down_sql=down_sql,
            up_func=up_func,
            down_func=down_func
        )
    
    def load_migrations_from_json(self, json_file: str) -> None:
        """
        Load migrations from a JSON file.
        
        Args:
            json_file: Path to the JSON file containing migrations
        """
        if not os.path.exists(json_file):
            logger.warning(f"Migrations JSON file does not exist: {json_file}")
            return
        
        try:
            with open(json_file, 'r') as f:
                migrations_data = json.load(f)
            
            for migration_data in migrations_data:
                version = migration_data.get('version')
                description = migration_data.get('description')
                
                if not version or not description:
                    logger.warning("Migration is missing version or description, skipping")
                    continue
                
                up_sql = migration_data.get('up_sql', [])
                down_sql = migration_data.get('down_sql', [])
                
                # Create and register migration
                migration = Migration(
                    version=version,
                    description=description,
                    up_sql=up_sql,
                    down_sql=down_sql
                )
                
                self.register_migration(migration)
                
        except Exception as e:
            logger.error(f"Error loading migrations from JSON file: {e}")
    
    def get_applied_migrations(self) -> List[str]:
        """
        Get a list of applied migration versions.
        
        Returns:
            List of applied migration versions
        """
        conn = None
        try:
            conn = get_db_connection(self.db_path)
            cursor = conn.execute(f"""
                SELECT version FROM {self.MIGRATIONS_TABLE}
                WHERE success = 1
                ORDER BY version
            """)
            return [row['version'] for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error getting applied migrations: {e}")
            return []
        finally:
            if conn:
                conn.close()
    
    def get_pending_migrations(self) -> List[str]:
        """
        Get a list of pending migration versions.
        
        Returns:
            List of pending migration versions
        """
        applied_versions = set(self.get_applied_migrations())
        all_versions = set(self.migrations.keys())
        
        return sorted(list(all_versions - applied_versions))
    
    def migrate(self, target_version: str = None) -> bool:
        """
        Migrate the database to the target version.
        
        Args:
            target_version: Target version (default: latest)
            
        Returns:
            True if successful, False otherwise
        """
        conn = None
        try:
            # Get applied migrations
            applied_versions = self.get_applied_migrations()
            
            # Get all versions
            all_versions = sorted(self.migrations.keys())
            
            # Determine target version
            if target_version is None:
                if not all_versions:
                    logger.info("No migrations to apply")
                    return True
                target_version = all_versions[-1]
            
            # Check if target version exists
            if target_version not in self.migrations:
                logger.error(f"Target version {target_version} does not exist")
                return False
            
            # Determine if upgrading or downgrading
            target_idx = all_versions.index(target_version)
            
            # Get the current version (the highest applied version)
            current_version = applied_versions[-1] if applied_versions else None
            current_idx = all_versions.index(current_version) if current_version in all_versions else -1
            
            # Create a backup before migration
            backup_path = f"{self.db_path}_backup_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
            if not backup_database(self.db_path, backup_path):
                logger.warning("Failed to create database backup before migration")
            
            # Perform migration
            conn = get_db_connection(self.db_path)
            
            if target_idx > current_idx:
                # Upgrading
                for version in all_versions[current_idx+1:target_idx+1]:
                    migration = self.migrations[version]
                    start_time = datetime.datetime.now()
                    
                    success = migration.upgrade(conn)
                    
                    if success:
                        # Record successful migration
                        execution_time = (datetime.datetime.now() - start_time).total_seconds()
                        self._record_migration(conn, migration, execution_time, True)
                        conn.commit()
                    else:
                        # Migration failed
                        conn.rollback()
                        logger.error(f"Migration to version {version} failed")
                        return False
            else:
                # Downgrading
                for version in reversed(all_versions[target_idx+1:current_idx+1]):
                    migration = self.migrations[version]
                    
                    success = migration.downgrade(conn)
                    
                    if success:
                        # Remove migration record
                        self._remove_migration_record(conn, version)
                        conn.commit()
                    else:
                        # Migration failed
                        conn.rollback()
                        logger.error(f"Downgrade from version {version} failed")
                        return False
            
            logger.info(f"Successfully migrated to version {target_version}")
            return True
            
        except Exception as e:
            logger.error(f"Error during migration: {e}")
            if conn:
                conn.rollback()
            return False
        finally:
            if conn:
                conn.close()
    
    def _record_migration(
        self, 
        conn: sqlite3.Connection, 
        migration: Migration, 
        execution_time: float,
        success: bool
    ) -> None:
        """
        Record a migration in the migrations table.
        
        Args:
            conn: Database connection
            migration: Applied migration
            execution_time: Migration execution time in seconds
            success: Whether the migration was successful
        """
        conn.execute(f"""
            INSERT INTO {self.MIGRATIONS_TABLE}
            (version, description, applied_at, execution_time, success)
            VALUES (?, ?, ?, ?, ?)
        """, (
            migration.version,
            migration.description,
            datetime.datetime.now().isoformat(),
            execution_time,
            1 if success else 0
        ))
    
    def _remove_migration_record(self, conn: sqlite3.Connection, version: str) -> None:
        """
        Remove a migration record from the migrations table.
        
        Args:
            conn: Database connection
            version: Migration version to remove
        """
        conn.execute(f"""
            DELETE FROM {self.MIGRATIONS_TABLE}
            WHERE version = ?
        """, (version,))
    
    def create_migration_file(self, description: str) -> str:
        """
        Create a new migration file.
        
        Args:
            description: Migration description
            
        Returns:
            Path to the created migration file
        """
        # Ensure migrations directory exists
        if not os.path.exists(self.migrations_dir):
            os.makedirs(self.migrations_dir)
        
        # Determine next version number
        all_versions = [int(v) for v in self.migrations.keys() if v.isdigit()]
        next_version = 1 if not all_versions else max(all_versions) + 1
        
        # Format version as 3-digit number
        version_str = f"{next_version:03d}"
        
        # Create migration filename
        slug = description.lower().replace(' ', '_')
        slug = re.sub(r'[^\w_]', '', slug)  # Remove non-alphanumeric characters
        
        filename = f"{version_str}_{slug}.py"
        file_path = os.path.join(self.migrations_dir, filename)
        
        # Create migration file
        with open(file_path, 'w') as f:
            f.write(f'''"""
Migration {version_str}: {description}
"""

# Migration description
description = "{description}"

# SQL statements for upgrading
up_sql = [
    """
    -- Add your SQL statements here
    """
]

# SQL statements for downgrading
down_sql = [
    """
    -- Add your SQL statements here
    """
]

# Optional Python function for complex upgrade logic
def up(conn):
    """
    Execute upgrade migration.
    
    Args:
        conn: Database connection
        
    Returns:
        True if successful, False otherwise
    """
    return True

# Optional Python function for complex downgrade logic
def down(conn):
    """
    Execute downgrade migration.
    
    Args:
        conn: Database connection
        
    Returns:
        True if successful, False otherwise
    """
    return True
''')
        
        logger.info(f"Created migration file: {file_path}")
        return file_path


def migrate_database(db_path: str, target_version: str = None) -> bool:
    """
    Convenience function to migrate a database to the target version.
    
    Args:
        db_path: Path to the database file
        target_version: Target version (default: latest)
        
    Returns:
        True if successful, False otherwise
    """
    manager = MigrationManager(db_path)
    manager.load_migrations_from_directory()
    return manager.migrate(target_version)


def create_migration(db_path: str, description: str) -> str:
    """
    Convenience function to create a new migration file.
    
    Args:
        db_path: Path to the database file
        description: Migration description
        
    Returns:
        Path to the created migration file
    """
    manager = MigrationManager(db_path)
    return manager.create_migration_file(description)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Database Migration Utility")
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Migrate command
    migrate_parser = subparsers.add_parser("migrate", help="Migrate database to target version")
    migrate_parser.add_argument("--db", required=True, help="Path to database file")
    migrate_parser.add_argument("--version", help="Target version (default: latest)")
    
    # Create migration command
    create_parser = subparsers.add_parser("create", help="Create a new migration file")
    create_parser.add_argument("--db", required=True, help="Path to database file")
    create_parser.add_argument("--description", required=True, help="Migration description")
    
    # Show migrations command
    status_parser = subparsers.add_parser("status", help="Show migration status")
    status_parser.add_argument("--db", required=True, help="Path to database file")
    
    args = parser.parse_args()
    
    if args.command == "migrate":
        if migrate_database(args.db, args.version):
            print("Migration successful!")
        else:
            print("Migration failed!")
            
    elif args.command == "create":
        file_path = create_migration(args.db, args.description)
        print(f"Created migration file: {file_path}")
        
    elif args.command == "status":
        manager = MigrationManager(args.db)
        manager.load_migrations_from_directory()
        
        applied = manager.get_applied_migrations()
        pending = manager.get_pending_migrations()
        
        print("Migration Status:")
        print(f"- Applied migrations: {len(applied)}")
        for version in applied:
            migration = manager.migrations.get(version)
            description = migration.description if migration else "Unknown"
            print(f"  - {version}: {description}")
        
        print(f"- Pending migrations: {len(pending)}")
        for version in pending:
            migration = manager.migrations.get(version)
            description = migration.description if migration else "Unknown"
            print(f"  - {version}: {description}")
    else:
        parser.print_help()
