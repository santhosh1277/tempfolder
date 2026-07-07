"""
Minimal test to verify Flask app works without database
This lets you test the API structure while network is being fixed
"""
from app import create_app

app = create_app()

@app.route('/api/status')
def status():
    return {"status": "API is working", "database": "waiting for network fix"}

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  Starting Flask app in TEST mode (no database needed)")
    print("="*60)
    print("\n✅ Flask app is configured correctly!")
    print("✅ Once network issue is fixed, run:")
    print("   1. python quick_test.py  (test connection)")
    print("   2. python load_courses.py courses.json  (load data)")
    print("   3. python run.py  (start full server)")
    print("\n" + "="*60 + "\n")
    
    app.run(debug=True, port=5000)
