
// JavaScript for the voting application
document.addEventListener('DOMContentLoaded', function() {
    // Automatically close alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const closeButton = alert.querySelector('.btn-close');
            if (closeButton) {
                closeButton.click();
            }
        }, 5000);
    });
    
    // Verify blockchain integrity when button is clicked
    const verifyButton = document.getElementById('verify-blockchain');
    if (verifyButton) {
        verifyButton.addEventListener('click', function() {
            fetch('/api/blockchain/verify')
                .then(response => response.json())
                .then(data => {
                    const statusElement = document.getElementById('blockchain-status');
                    document.getElementById('blocks-count').textContent = data.blocks;
                    document.getElementById('pending-votes').textContent = data.pending_votes;
                    
                    if (data.valid) {
                        statusElement.className = 'badge bg-success';
                        statusElement.textContent = 'Valid ✓';
                    } else {
                        statusElement.className = 'badge bg-danger';
                        statusElement.textContent = 'Invalid ❌';
                    }
                })
                .catch(err => console.error('Error verifying blockchain:', err));
        });
    }
});
