#!/usr/bin/env python
"""
Migration Script - Replace old files with corrected versions
Run this once to deploy the production-safe updates.
"""

import os
import shutil
from pathlib import Path

APP_DIR = Path(__file__).parent
BACKUP_SUFFIX = '.backup_old'

def migrate():
    """Migrate to corrected versions."""
    
    print("=" * 80)
    print("PRODUCTION FIX MIGRATION")
    print("=" * 80)
    
    # Backup original files
    print("\n[1] Backing up original files...")
    
    app_file = APP_DIR / 'app.py'
    app_corrected = APP_DIR / 'app_corrected.py'
    
    predict_file = APP_DIR / 'model' / 'predict.py'
    predict_corrected = APP_DIR / 'model' / 'predict_corrected.py'
    
    if app_file.exists():
        backup_path = app_file.parent / f'app.py{BACKUP_SUFFIX}'
        shutil.copy(app_file, backup_path)
        print(f"  ✓ Backed up app.py -> {backup_path.name}")
    
    if predict_file.exists():
        backup_path = predict_file.parent / f'predict.py{BACKUP_SUFFIX}'
        shutil.copy(predict_file, backup_path)
        print(f"  ✓ Backed up predict.py -> {backup_path.name}")
    
    # Replace files
    print("\n[2] Deploying corrected versions...")
    
    if app_corrected.exists() and app_file.exists():
        os.remove(app_file)
        shutil.copy(app_corrected, app_file)
        print(f"  ✓ Deployed app.py")
    elif app_corrected.exists():
        shutil.copy(app_corrected, app_file)
        print(f"  ✓ Deployed app.py")
    else:
        print(f"  ✗ app_corrected.py not found!")
    
    if predict_corrected.exists() and predict_file.exists():
        os.remove(predict_file)
        shutil.copy(predict_corrected, predict_file)
        print(f"  ✓ Deployed predict.py")
    elif predict_corrected.exists():
        shutil.copy(predict_corrected, predict_file)
        print(f"  ✓ Deployed predict.py")
    else:
        print(f"  ✗ predict_corrected.py not found!")
    
    # Update requirements
    print("\n[3] Requirements updated:", "requirements.txt" in os.listdir(APP_DIR))
    
    # Verify
    print("\n[4] Verifying deployment...")
    
    if app_file.exists():
        with open(app_file) as f:
            content = f.read()
            if 'load_model_global' in content:
                print("  ✓ app.py contains model loading fixes")
            if 'pdf2image' in content:
                print("  ✓ app.py contains PDF support")
            if 'initialize_models' in content:
                print("  ✓ app.py contains startup initialization")
    
    if predict_file.exists():
        with open(predict_file) as f:
            content = f.read()
            if 'load_model_global' in content:
                print("  ✓ predict.py contains global model loading")
            if 'IMAGE_SIZE = 128' in content:
                print("  ✓ predict.py has correct image size (128)")
    
    print("\n" + "=" * 80)
    print("MIGRATION COMPLETE")
    print("=" * 80)
    print("\nNext steps:")
    print("  1. pip install -r requirements.txt")
    print("  2. python app.py")
    print("  3. Visit http://localhost:5000")
    print("\nCheck app.log for detailed logs")
    print("Original files backed up with .backup_old suffix")
    print("\n" + "=" * 80)

if __name__ == '__main__':
    try:
        migrate()
        print("\n✓ Migration successful!")
    except Exception as e:
        print(f"\n✗ Migration failed: {e}")
        import traceback
        traceback.print_exc()
