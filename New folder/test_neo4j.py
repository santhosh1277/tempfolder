from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

load_dotenv()

uri = os.getenv('NEO4J_URI', 'neo4j://127.0.0.1:7687')
user = os.getenv('NEO4J_USER', 'neo4j')
password = os.getenv('NEO4J_PASSWORD', 'neo4j')
database = os.getenv('NEO4J_DATABASE', 'stepbeyondstudentdatabase')

print(f"Testing Neo4j connection...")
print(f"URI: {uri}")
print(f"User: {user}")
print(f"Database: {database}")
print(f"Password: {'*' * len(password)}")

try:
    driver = GraphDatabase.driver(uri, auth=(user, password))
    driver.verify_connectivity()
    print("\n✅ Connection successful!")
    
    # Test default database
    try:
        with driver.session() as session:
            result = session.run("RETURN 1 AS test")
            print(f"✅ Default database is accessible!")
    except Exception as e:
        print(f"⚠️ Default database error: {e}")
    
    # Test custom database access
    try:
        with driver.session(database=database) as session:
            result = session.run("RETURN 1 AS test")
            print(f"✅ Database '{database}' is accessible!")
    except Exception as e:
        print(f"⚠️ Database '{database}' does not exist or is not accessible")
        print(f"   Creating database '{database}'...")
        try:
            with driver.session(database="system") as session:
                session.run(f"CREATE DATABASE {database} IF NOT EXISTS")
                print(f"✅ Database '{database}' created successfully!")
        except Exception as create_error:
            print(f"❌ Failed to create database: {create_error}")
    
    driver.close()
except Exception as e:
    print(f"\n❌ Connection failed: {e}")
    print("\nPossible issues:")
    print("1. Neo4j server is not running")
    print("2. Wrong password in .env file")
    print(f"3. Database '{database}' does not exist")
    print("4. Neo4j is not listening on 127.0.0.1:7687")
