#!/usr/bin/env python3
"""
Verify Neo4j setup and initialize database if needed
"""

from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

load_dotenv()

def verify_neo4j_setup():
    """Verify Neo4j connection and database setup"""
    
    uri = os.getenv('NEO4J_URI', 'neo4j://127.0.0.1:7687')
    user = os.getenv('NEO4J_USER', 'neo4j')
    password = os.getenv('NEO4J_PASSWORD', 'neo4j')
    database = os.getenv('NEO4J_DATABASE', 'neo4j')
    
    print("=" * 60)
    print("NEO4J SETUP VERIFICATION")
    print("=" * 60)
    print(f"\nConnecting to Neo4j...")
    print(f"  URI: {uri}")
    print(f"  User: {user}")
    print(f"  Database: {database}")
    
    try:
        driver = GraphDatabase.driver(uri, auth=(user, password))
        driver.verify_connectivity()
        print("\n✅ Connected to Neo4j successfully!")
        
        # Check if we can access the database
        try:
            with driver.session(database=database) as session:
                result = session.run("RETURN 1 AS test")
                result.consume()
                print(f"✅ Database '{database}' is accessible!")
        except Exception as db_error:
            print(f"⚠️  Database '{database}' not accessible: {db_error}")
            print(f"    Using default 'neo4j' database instead...")
        
        # Check for courses
        print("\nChecking for data...")
        try:
            with driver.session(database=database) as session:
                course_count = session.run("MATCH (c:Course) RETURN count(c) as count").single()['count']
                college_count = session.run("MATCH (c:College) RETURN count(c) as count").single()['count']
                
                print(f"  Courses in database: {course_count}")
                print(f"  Colleges in database: {college_count}")
                
                if course_count == 0 and college_count == 0:
                    print("\n⚠️  No data found in database!")
                    print("   You need to load data using load_courses.py or import from JSON")
                else:
                    print("\n✅ Database has data!")
        except Exception as query_error:
            print(f"  Could not query data: {query_error}")
        
        driver.close()
        print("\n✅ Setup verification complete!")
        
    except Exception as e:
        print(f"\n❌ Connection failed: {e}")
        print("\nPossible solutions:")
        print("  1. Make sure Neo4j is running (run: neo4j start)")
        print("  2. Check your NEO4J_URI, NEO4J_USER, and NEO4J_PASSWORD in .env")
        print("  3. Verify firewall is not blocking port 7687")
        print("  4. For Windows Firewall issues, run: fix_firewall.bat")
        return False
    
    return True


if __name__ == "__main__":
    verify_neo4j_setup()
