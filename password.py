import re

def check_password_strength(password):
    checks = {
        "Uppercase letter": re.search(r"[A-Z]", password),
        "Lowercase letter": re.search(r"[a-z]", password),
        "Number": re.search(r"[0-9]", password),
        "Special symbol": re.search(r"[!@#$%^&*()_+\-=\[\]{};':\",.<>/?]", password)
    }

    passed = sum(1 for c in checks.values() if c)

    if passed <= 2:
        strength = "WEAK 🔴"
    elif passed == 3:
        strength = "MEDIUM 🟠"
    else:
        strength = "STRONG 🟢"

    print("\n🔐 Password Evaluation Result")
    print("-" * 35)
    print(f"Strength Level : {strength}")

    missing = [name for name, ok in checks.items() if not ok]
    if missing:
        print("\n⚠ Missing Elements:")
        for item in missing:
            print(f" - {item}")
    else:
        print("\n✅ All security elements are present")

# -------- MAIN PROGRAM --------
password = input("Enter your secret key: ")
check_password_strength(password)
