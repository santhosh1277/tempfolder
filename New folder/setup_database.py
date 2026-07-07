from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

load_dotenv()

uri = os.getenv('NEO4J_URI', 'neo4j+s://83bd5f9e.databases.neo4j.io')
user = os.getenv('NEO4J_USERNAME', '83bd5f9e')
password = os.getenv('NEO4J_PASSWORD', 'HTNiy4et2Ikq9bNbBiDMyi21Wz7AxrkrgyrSLABtLYM')
database = os.getenv('NEO4J_DATABASE', '83bd5f9e')
instancename = os.getenv('NEO4J_INSTANCE', 'StepBeyond')

print(f"Creating Neo4j database: {database}")

try:
    driver = GraphDatabase.driver(uri, auth=(user, password))
    driver.verify_connectivity()
    print("✅ Connected to Neo4j!")
    
    # Create database using system database
    with driver.session(database="system") as session:
        # Check if database exists
        result = session.run("SHOW DATABASES")
        databases = [record["name"] for record in result]
        
        if database in databases:
            print(f"✅ Database '{database}' already exists!")
        else:
            print(f"Creating database '{database}'...")
            session.run("CREATE DATABASE $db IF NOT EXISTS", db=database)
            print(f"✅ Database '{database}' created successfully!")
    
    # Test the database
    with driver.session(database=database) as session:
        result = session.run("RETURN 1 AS test")
        print(f"✅ Database '{database}' is accessible and working!")
    
    driver.close()
    print("\n✅ All setup complete! Ready to start Flask API.")
    
except Exception as e:
    print(f"❌ Error: {e}")
