"""Quick test to verify Neo4j connection before loading courses"""
from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

load_dotenv()

uri = os.getenv('NEO4J_URI')
user = os.getenv('NEO4J_USER')
password = os.getenv('NEO4J_PASSWORD')

print("Testing connection to Neo4j AuraDB...")
print(f"URI: {uri}")
print("\n⏳ Attempting connection... (this may take up to 30 seconds)")

try:
    driver = GraphDatabase.driver(
        uri, 
        auth=(user, password), 
        connection_timeout=30,
        max_connection_lifetime=3600,
        connection_acquisition_timeout=60
    )
    print("⏳ Verifying connectivity...")
    driver.verify_connectivity()
    print("✅ Successfully connected to Neo4j!")
    
    # Count existing courses
    with driver.session() as session:
        result = session.run("MATCH (c:Course) RETURN count(c) as count")
        count = result.single()['count']
        print(f"📊 Current courses in database: {count}")
    
    driver.close()
except Exception as e:
    print(f"❌ Connection failed: {str(e)[:100]}")
    print("\n⚠️  Please ensure:")
    print("   1. Your Neo4j AuraDB instance is RUNNING (not paused)")
    print("   2. Visit https://console.neo4j.io/ to check status")
    print("   3. Click 'Resume' if the instance is paused")
