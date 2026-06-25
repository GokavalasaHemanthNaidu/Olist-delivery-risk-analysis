import pytest
import sqlite3
import pandas as pd
from pathlib import Path
import sys

# Add src to path
base_dir = Path(__file__).parent.parent
sys.path.append(str(base_dir))

from src.features import haversine_distance

def test_haversine_distance():
    # Test distance between two known points (approx)
    # Sao Paulo: -23.5505, -46.6333
    # Rio de Janeiro: -22.9068, -43.1729
    # Distance is approx 358 km
    dist = haversine_distance(-23.5505, -46.6333, -22.9068, -43.1729)
    assert 350 < dist < 370

def test_schema_sql_syntax():
    """Test that the schema can be executed without syntax errors on an in-memory db"""
    schema_path = base_dir / "sql" / "01_schema.sql"
    assert schema_path.exists()
    
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    
    with open(schema_path, "r") as f:
        cursor.executescript(f.read())
        
    # Check if tables were created
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]
    assert "orders" in tables
    assert "customers" in tables
    assert "products" in tables
    
    conn.close()
