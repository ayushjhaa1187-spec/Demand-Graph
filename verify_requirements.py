import sys
import re

def verify_requirements(filepath='requirements.txt'):
    try:
        with open(filepath, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"Error: {filepath} not found")
        sys.exit(1)

    failed = False
    vulnerabilities = []

    for line in lines:
        line = line.strip()
        if not line or line.startswith('#'):
            continue

        # Check for pinned version
        if '==' not in line:
            print(f"Error: Dependency not pinned: {line}")
            failed = True
            continue

        package, version = line.split('==')
        package = package.strip()
        version = version.strip()

        # Specific vulnerability checks
        if package == 'python-multipart':
            try:
                # Basic version parsing (major.minor.patch)
                parts = list(map(int, version.split('.')))
                while len(parts) < 3:
                    parts.append(0)

                major, minor, patch = parts[:3]

                # Check for >= 0.0.20
                if major == 0 and minor == 0 and patch < 20:
                     vulnerabilities.append(f"Vulnerable or outdated python-multipart version {version}. Must be >= 0.0.20 for security/compatibility.")
                     failed = True
            except ValueError:
                print(f"Warning: Could not parse version {version} for {package}")

    if vulnerabilities:
        for v in vulnerabilities:
            print(f"Security Error: {v}")

    if failed:
        sys.exit(1)
    else:
        print("Success: All dependencies pinned and basic security checks passed.")

if __name__ == "__main__":
    verify_requirements()
