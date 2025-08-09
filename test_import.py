import sys
sys.path.append('.')

try:
    from app.main import app
    print("✅ App imports successfully!")
    print("🚀 FastAPI application is ready to start")
except Exception as e:
    print(f"❌ Error importing app: {e}")
    import traceback
    traceback.print_exc()
