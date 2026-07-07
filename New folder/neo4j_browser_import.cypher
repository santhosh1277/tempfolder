// Copy this Cypher query to Neo4j Browser
// Go to: https://console.neo4j.io/ -> Open your database -> Query tab

// First, let's create an index for better performance
CREATE INDEX course_id_index IF NOT EXISTS FOR (c:Course) ON (c.courseId);

// You'll need to load the JSON file through Neo4j Browser
// Since the JSON is too large, we'll use a different approach:
// 1. Upload courses.json to a cloud storage (Google Drive, Dropbox, etc.)
// 2. Get a direct download link
// 3. Use LOAD CSV or apoc.load.json

// Alternative: Create courses one by one using the API after the server is running
// The courses will be loaded through your Flask API endpoints instead

// Check current courses count
MATCH (c:Course) RETURN count(c) as totalCourses;
