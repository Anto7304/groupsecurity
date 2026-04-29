import re
import tkinter as tk
import datetime

def check_password_policy(password):
    """
    Enforces university password policy:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character
    """
    score = 0
    feedback = []
    
    # Rule 1: Length
    if len(password) >= 8:
        score += 1
    else:
        feedback.append(" Password must be at least 8 characters long")
    
    # Rule 2: Uppercase
    if re.search(r"[A-Z]", password):
        score += 1
    else:
        feedback.append("   Password must contain at least one uppercase letter (A-Z)")
    
    # Rule 3: Lowercase
    if re.search(r"[a-z]", password):
        score += 1
    else:
        feedback.append("   Password must contain at least one lowercase letter (a-z)")
    
    # Rule 4: Digit
    if re.search(r"\d", password):
        score += 1
    else:
        feedback.append("   Password must contain at least one digit (0-9)")
    
    # Rule 5: Special character
    if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        score += 1
    else:
        feedback.append("   Password must contain at least one special character (!@#$%^&* etc.)")
    
    if score == 5:
        return True, "    Password complies with university policy."
    else:
        return False, "   Policy violations:\n" + "\n".join(feedback)

def log_violation(username, password_attempt):
    """Log failed password attempts for audit purposes"""
    with open("password_violations.log", "a") as log:
        log.write(f"{datetime.datetime.now()} - USER: {username} - VIOLATION: {password_attempt[:3]}***\n")

def check_password():
    username = username_entry.get()
    password = password_entry.get()
    is_valid, message = check_password_policy(password)
    result_text.delete(1.0, tk.END)
    result_text.insert(tk.END, message)
    if is_valid:
        result_text.insert(tk.END, "\n\nPassword accepted.")
    else:
        result_text.insert(tk.END, "\n\nPassword rejected. Please choose a stronger password.")
        log_violation(username, password)

# Create the main window
root = tk.Tk()
root.title("University Password Policy Enforcement System")
root.geometry("500x400")

# Username label and entry
username_label = tk.Label(root, text="Username:")
username_label.pack(pady=5)
username_entry = tk.Entry(root, width=40)
username_entry.pack(pady=5)

# Password label and entry
password_label = tk.Label(root, text="Enter new password:")
password_label.pack(pady=5)
password_entry = tk.Entry(root, width=40, show="*")
password_entry.pack(pady=5)

# Check button
check_button = tk.Button(root, text="Check Password", command=check_password)
check_button.pack(pady=10)

# Result text area
result_text = tk.Text(root, height=10, width=50, wrap=tk.WORD)
result_text.pack(pady=5)

# Start the GUI event loop
root.mainloop()