import subprocess
import sys

modules = [
    'modules/01_data_enrichment.py',
    'modules/02_ml_models.py',
    'modules/03_optimization.py',
]

for module in modules:
    print(f'\n{"="*50}')
    print(f'RUNNING: {module}')
    print('='*50)
    result = subprocess.run(
        [sys.executable, module],
        capture_output=False,
        text=True
    )
    if result.returncode != 0:
        print(f'ERROR in {module} — stopping.')
        break
    print(f'COMPLETED: {module}')

print('\nAll modules complete.')
