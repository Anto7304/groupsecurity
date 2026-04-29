const form = document.getElementById('encryptForm');
const resultPanel = document.getElementById('resultPanel');
const statusPill = document.getElementById('statusPill');
const resetButton = document.getElementById('resetButton');

const encryptedPackageEl = document.getElementById('encryptedPackage');
const publicKeyEl = document.getElementById('publicKey');
const privateKeyEl = document.getElementById('privateKey');
const aesKeyEl = document.getElementById('aesKey');
const nonceEl = document.getElementById('nonce');
const tagEl = document.getElementById('tag');
const verificationEl = document.getElementById('verification');

const copyButtons = document.querySelectorAll('.copy-button');

function setStatus(message, type = 'success') {
    statusPill.textContent = message;
    statusPill.classList.toggle('error', type === 'error');
}

function fillOutput(data) {
    encryptedPackageEl.textContent = JSON.stringify(data.encrypted_package, null, 2);
    publicKeyEl.textContent = data.public_key_pem;
    privateKeyEl.textContent = data.private_key_pem;
    aesKeyEl.textContent = `${data.aes_key_b64}\n\nHEX: ${data.aes_key_hex}`;
    nonceEl.textContent = `${data.nonce_b64}\n\nHEX: ${data.nonce_hex}`;
    tagEl.textContent = `${data.tag_b64}\n\nHEX: ${data.tag_hex}`;
    verificationEl.textContent = `Original Message: ${data.original_message}\nDecrypted Message: ${data.decrypted_message}\nVerification: ${data.verification_passed ? 'PASS' : 'FAIL'}`;
}

function copyToClipboard(targetId) {
    const target = document.getElementById(targetId);
    if (!target) return;

    navigator.clipboard.writeText(target.textContent)
        .then(() => {
            setStatus('Copied to clipboard', 'success');
            setTimeout(() => setStatus('Encryption result ready', 'success'), 1200);
        })
        .catch(() => {
            setStatus('Copy failed. Please copy manually.', 'error');
        });
}

copyButtons.forEach(button => {
    button.addEventListener('click', () => {
        copyToClipboard(button.dataset.target);
    });
});

resetButton.addEventListener('click', () => {
    resultPanel.classList.add('hidden');
    setStatus('Encryption result ready', 'success');
    document.getElementById('message').value = '';
});

form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const message = document.getElementById('message').value.trim();
    if (!message) {
        setStatus('Please enter a secret message first.', 'error');
        return;
    }

    resultPanel.classList.remove('hidden');
    setStatus('Encrypting message...', 'success');
    encryptedPackageEl.textContent = 'Loading...';
    publicKeyEl.textContent = '';
    privateKeyEl.textContent = '';
    aesKeyEl.textContent = '';
    nonceEl.textContent = '';
    tagEl.textContent = '';
    verificationEl.textContent = '';

    try {
        const response = await fetch('/encrypt', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message })
        });

        const data = await response.json();
        if (!response.ok || !data.success) {
            setStatus(data.error || 'Encryption failed.', 'error');
            encryptedPackageEl.textContent = '';
            return;
        }

        fillOutput(data);
        setStatus('Encryption complete — copy any block to use it.', 'success');
    } catch (error) {
        setStatus('Network error. Please try again.', 'error');
        encryptedPackageEl.textContent = '';
    }
});