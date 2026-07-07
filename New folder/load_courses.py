"""
Bulk loader script for importing courses from JSON file to Neo4j database
Usage: python load_courses.py <path_to_json_file>
"""

import json
import sys
from app import create_app
from app.repositories.course_repository import bulk_create_courses

def load_courses_from_file(json_file_path):
    """Load courses from JSON file and insert into Neo4j"""
    
    # Create Flask app context
    app = create_app()
    
    with app.app_context():
        print(f"Loading courses from {json_file_path}...")
        
        # Read JSON file
        try:
            with open(json_file_path, 'r', encoding='utf-8') as f:
                courses_data = json.load(f)
        except FileNotFoundError:
            print(f"Error: File {json_file_path} not found!")
            return
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON format - {e}")
            return
        
        # Ensure it's a list
        if not isinstance(courses_data, list):
            print("Error: JSON file should contain an array of course objects")
            return
        
        print(f"Found {len(courses_data)} courses to import...")
        
        # Optional: Clear existing courses (uncomment if needed)
        # clear = input("Do you want to clear existing courses first? (yes/no): ")
        # if clear.lower() == 'yes':
        #     driver = get_driver()
        #     with driver.session() as session:
        #         result = session.run("MATCH (c:Course) DELETE c")
        #         print("Existing courses cleared.")
        
        # Bulk insert courses
        try:
            created_count = bulk_create_courses(courses_data)
            print(f"\n✓ Successfully imported {created_count} courses!")
        except Exception as e:
            print(f"\n✗ Error importing courses: {e}")
            import traceback
            traceback.print_exc()


def create_sample_json():
    """Create a sample JSON file with the correct format"""
    sample_data = [
        {
            "courseId": "1",
            "courseTitle": "International Business",
            "code": "AC120",
            "college": "2",
            "level": "level8.jpg",
            "pointsCurrent": "278",
            "years": "3 Years",
            "courseCategory": "2",
            "courseCopy": "<p>The programme focuses on the international aspects of business...</p>",
            "collegeMore": None,
            "province": "D",
            "county": None,
            "sector1": "5",
            "sector2": None,
            "sector3": None,
            "sector4": None,
            "careerInterests1": "E",
            "careerInterests2": "S",
            "careerInterests3": "I",
            "qqi1": None,
            "irishSkills": "0",
            "fetac1": "notes",
            "noMaths": "0",
            "fMaths": "1",
            "hMaths": "0",
            "science": "0",
            "language": "0",
            "searchString": None,
            "pointsCopy": None,
            "courseSummary": None,
            "tags": None,
            "sym1": None,
            "sym2": None,
            "pointsPrevious": "269"
        }
    ]
    
    with open('courses_sample.json', 'w', encoding='utf-8') as f:
        json.dump(sample_data, f, indent=2, ensure_ascii=False)
    
    print("✓ Sample JSON file created: courses_sample.json")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python load_courses.py <path_to_json_file>")
        print("\nOr to create a sample JSON file:")
        print("python load_courses.py --sample")
        sys.exit(1)
    
    if sys.argv[1] == "--sample":
        create_sample_json()
    else:
        load_courses_from_file(sys.argv[1])
