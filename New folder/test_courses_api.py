"""Quick test script for courses API"""
import requests

print("Testing Course APIs...\n")

# Test 1: Get first 3 courses
print("1. Getting first 3 courses:")
response = requests.get("http://localhost:5000/api/courses?limit=3")
data = response.json()
print(f"   Status: {response.status_code}")
print(f"   Count: {data.get('count')}")
print(f"   First course: {data['courses'][0]['courseTitle']}\n")

# Test 2: Search for Business courses
print("2. Searching for 'Business' courses:")
response = requests.get("http://localhost:5000/api/courses/search?q=Business&limit=3")
data = response.json()
print(f"   Status: {response.status_code}")
print(f"   Found: {data.get('count')} courses")
if data.get('courses'):
    for course in data['courses']:
        print(f"   - {course['courseTitle']} ({course['code']})")
print()

# Test 3: Get specific course by ID
print("3. Getting course ID '1':")
response = requests.get("http://localhost:5000/api/courses/1")
data = response.json()
print(f"   Status: {response.status_code}")
if data.get('course'):
    course = data['course']
    print(f"   Title: {course['courseTitle']}")
    print(f"   Code: {course['code']}")
    print(f"   Years: {course['years']}")
    print(f"   Points: {course['pointsCurrent']}")

print("\n✓ All tests completed!")
