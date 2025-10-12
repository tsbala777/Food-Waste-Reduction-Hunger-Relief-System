// Common utility functions for the Food Relief System

// Format timestamp
function formatTimestamp(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Show notification
function showNotification(message, type = 'success') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed top-0 end-0 m-3`;
    alertDiv.style.zIndex = '9999';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

// Validate coordinates
function validateCoordinates(lat, lon) {
    if (lat < -90 || lat > 90) {
        return { valid: false, error: 'Latitude must be between -90 and 90' };
    }
    if (lon < -180 || lon > 180) {
        return { valid: false, error: 'Longitude must be between -180 and 180' };
    }
    return { valid: true };
}

// Get freshness color
function getFreshnessColor(freshness) {
    if (freshness > 0.7) return 'success';
    if (freshness > 0.5) return 'warning';
    return 'danger';
}

// Get urgency badge
function getUrgencyBadge(urgency) {
    const badges = {
        1: { color: 'info', text: 'Low' },
        2: { color: 'warning', text: 'Medium' },
        3: { color: 'danger', text: 'High' }
    };
    return badges[urgency] || badges[1];
}

// Get priority badge
function getPriorityBadge(score) {
    if (score > 200) return { color: 'danger', text: 'Critical' };
    if (score > 100) return { color: 'warning', text: 'High' };
    return { color: 'success', text: 'Normal' };
}

// Format number with commas
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

// Debounce function
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Export functions
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        formatTimestamp,
        showNotification,
        validateCoordinates,
        getFreshnessColor,
        getUrgencyBadge,
        getPriorityBadge,
        formatNumber,
        debounce
    };
}
