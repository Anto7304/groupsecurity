function checkPasswordPolicy(password) {
    let score = 0;
    let feedback = [];

    // Rule 1: Length
    if (password.length >= 8) {
        score += 1;
    } else {
        feedback.push("Password must be at least 8 characters long");
    }

    // Rule 2: Uppercase
    if (/[A-Z]/.test(password)) {
        score += 1;
    } else {
        feedback.push("Password must contain at least one uppercase letter (A-Z)");
    }

    // Rule 3: Lowercase
    if (/[a-z]/.test(password)) {
        score += 1;
    } else {
        feedback.push("Password must contain at least one lowercase letter (a-z)");
    }

    // Rule 4: Digit
    if (/\d/.test(password)) {
        score += 1;
    } else {
        feedback.push("Password must contain at least one digit (0-9)");
    }

    // Rule 5: Special character
    if (/[!@#$%^&*(),.?":{}|<>]/.test(password)) {
        score += 1;
    } else {
        feedback.push("Password must contain at least one special character (!@#$%^&* etc.)");
    }

    return { score, feedback, isValid: score === 5 };
}

function updateRules(password) {
    const result = checkPasswordPolicy(password);
    
    document.getElementById('length').checked = password.length >= 8;
    document.getElementById('uppercase').checked = /[A-Z]/.test(password);
    document.getElementById('lowercase').checked = /[a-z]/.test(password);
    document.getElementById('digit').checked = /\d/.test(password);
    document.getElementById('special').checked = /[!@#$%^&*(),.?":{}|<>]/.test(password);
    
    // Update strength bar
    const strengthBar = document.getElementById('strength-bar');
    const strengthText = document.getElementById('strength-text');
    const percentage = (result.score / 5) * 100;
    strengthBar.style.setProperty('--strength-width', `${percentage}%`);
    
    let strengthLabel = 'Very Weak';
    if (result.score >= 5) strengthLabel = 'Strong';
    else if (result.score >= 3) strengthLabel = 'Medium';
    else if (result.score >= 1) strengthLabel = 'Weak';
    
    strengthText.textContent = `Password Strength: ${strengthLabel}`;
}

function logViolation(username, passwordAttempt) {
    // Since we can't write to a file in client-side JS, we'll log to console
    // In a real application, this would be sent to a server
    console.log(`${new Date().toISOString()} - USER: ${username} - VIOLATION: ${passwordAttempt.substring(0, 3)}***`);
}

document.getElementById('password').addEventListener('input', function() {
    const password = this.value;
    updateRules(password);
});

document.getElementById('passwordForm').addEventListener('submit', function(e) {
    e.preventDefault();

    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const resultDiv = document.getElementById('result');

    const result = checkPasswordPolicy(password);

    if (result.isValid) {
        resultDiv.textContent = "Password complies with university policy.\n\nPassword accepted.";
        resultDiv.className = 'result success';
    } else {
        resultDiv.textContent = "Password rejected. Please choose a stronger password.\n\nPolicy violations:\n" + result.feedback.join("\n");
        resultDiv.className = 'result error';
        logViolation(username, password);
    }
});