"""
Setup Verification Script
Checks that all ML components are properly integrated
"""

import os
import sys
from pathlib import Path

def check_files():
    """Check required files exist"""
    files_to_check = [
        ('Notebook', 'emotion_model_training.ipynb'),
        ('Dual Analyzer', 'app/services/dual_emotion_analyzer.py'),
        ('Updated Manual Text', 'app/pages/manual_text.py'),
        ('ML Guide', 'docs/ML_TRAINING_GUIDE.md'),
        ('Dataset', 'combined_emotion.csv'),
        ('Requirements', 'requirements.txt'),
    ]
    
    print("=" * 60)
    print("ML INTEGRATION VERIFICATION")
    print("=" * 60)
    
    all_good = True
    for name, path in files_to_check:
        exists = Path(path).exists()
        status = "✓" if exists else "✗"
        print(f"{status} {name:25s} {path}")
        if not exists:
            all_good = False
    
    print("=" * 60)
    return all_good

def check_dependencies():
    """Check required packages"""
    print("\nCritical ML Dependencies:")
    print("-" * 60)
    
    packages = {
        'sklearn': 'scikit-learn',
        'xgboost': 'xgboost',
        'imblearn': 'imbalanced-learn',
        'transformers': 'transformers',
        'streamlit': 'streamlit',
    }
    
    missing = []
    for module, package in packages.items():
        try:
            __import__(module)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} - NOT INSTALLED")
            missing.append(package)
    
    print("=" * 60)
    return missing

def next_steps():
    """Print next steps"""
    print("\nNEXT STEPS:")
    print("=" * 60)
    print("""
1. INSTALL DEPENDENCIES
   pip install -r requirements.txt

2. TRAIN THE MODEL
   - Open: emotion_model_training.ipynb
   - Run all cells (takes 5-10 minutes)
   - Check output: models/custom_emotion_model/

3. RUN THE DASHBOARD
   streamlit run app/main.py

4. TEST DUAL MODELS
   - Go to Manual Text page
   - Check "🤖 Dual Model Comparison" box
   - Enter text and click Analyze
   - See side-by-side predictions

5. BATCH PROCESSING
   - Switch to "Batch Input" tab
   - Paste multiple texts
   - View agreement rate and comparison charts
""")
    print("=" * 60)

if __name__ == "__main__":
    files_ok = check_files()
    missing_deps = check_dependencies()
    next_steps()
    
    if files_ok and not missing_deps:
        print("\n✅ All components ready! Proceed to training.")
    elif files_ok:
        print(f"\n⚠️  Missing {len(missing_deps)} packages. Install with:")
        print(f"   pip install {' '.join(missing_deps)}")
    else:
        print("\n✗ Some files missing. Check paths above.")
