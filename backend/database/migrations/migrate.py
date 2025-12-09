"""
Database migration script
"""
from alembic import command
from alembic.config import Config
import os

def run_migrations():
    """Run database migrations"""
    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Create Alembic configuration
    alembic_cfg = Config(os.path.join(current_dir, "alembic.ini"))
    
    # Set the script location
    alembic_cfg.set_main_option("script_location", os.path.join(current_dir, "versions"))
    
    try:
        # Run migrations
        command.upgrade(alembic_cfg, "head")
        print("Migrations completed successfully")
    except Exception as e:
        print(f"Migration failed: {e}")
        raise