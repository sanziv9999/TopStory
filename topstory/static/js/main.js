// Main JavaScript for Top Story

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initializeMobileMenu();
    initializeSearch();
    initializeArticleCards();
    initializeLazyLoading();
});

// Mobile menu functionality
function initializeMobileMenu() {
    const mobileMenuButton = document.getElementById('mobile-menu-button');
    const mobileMenu = document.getElementById('mobile-menu');
    const mobileMenuClose = document.getElementById('mobile-menu-close');
    const mobileMenuOverlay = document.getElementById('mobile-menu-overlay');

    if (!mobileMenuButton || !mobileMenu) return;

    function openMobileMenu() {
        mobileMenu.classList.add('open');
        if (mobileMenuOverlay) {
            mobileMenuOverlay.classList.remove('hidden');
        }
        document.body.style.overflow = 'hidden';
    }

    function closeMobileMenu() {
        mobileMenu.classList.remove('open');
        if (mobileMenuOverlay) {
            mobileMenuOverlay.classList.add('hidden');
        }
        document.body.style.overflow = 'auto';
    }

    mobileMenuButton.addEventListener('click', openMobileMenu);
    if (mobileMenuClose) {
        mobileMenuClose.addEventListener('click', closeMobileMenu);
    }
    if (mobileMenuOverlay) {
        mobileMenuOverlay.addEventListener('click', closeMobileMenu);
    }

    // Close mobile menu on escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeMobileMenu();
        }
    });
}

// Search functionality
function initializeSearch() {
    const searchInput = document.getElementById('search-input');
    if (!searchInput) return;

    // Auto-focus search input on homepage
    if (window.location.pathname === '/') {
        searchInput.focus();
    }

    // Search on Enter key
    searchInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            performSearch();
        }
    });

    // Auto-complete suggestions (basic implementation)
    searchInput.addEventListener('input', function() {
        const query = this.value.trim();
        if (query.length > 2) {
            // Could implement auto-complete here
            console.log('Search query:', query);
        }
    });
}

// Article card interactions
function initializeArticleCards() {
    const articleCards = document.querySelectorAll('.article-card');
    
    articleCards.forEach(card => {
        // Add click tracking
        card.addEventListener('click', function(e) {
            const link = this.querySelector('a');
            if (link && !e.target.closest('button')) {
                // Track article click
                trackArticleClick(link.href);
            }
        });

        // Add hover effects
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-4px)';
        });

        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
}

// Lazy loading for images
function initializeLazyLoading() {
    const images = document.querySelectorAll('img[data-src]');
    
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });

        images.forEach(img => imageObserver.observe(img));
    } else {
        // Fallback for older browsers
        images.forEach(img => {
            img.src = img.dataset.src;
        });
    }
}

// Search function
function performSearch() {
    const searchInput = document.getElementById('search-input');
    if (!searchInput) return;
    
    const query = searchInput.value.trim();
    if (query) {
        window.location.href = `/search/?q=${encodeURIComponent(query)}`;
    }
}

// Article tracking
function trackArticleClick(url) {
    // Send analytics data
    if (typeof gtag !== 'undefined') {
        gtag('event', 'article_click', {
            'article_url': url
        });
    }
    
    // Store in localStorage for offline tracking
    const clicks = JSON.parse(localStorage.getItem('article_clicks') || '[]');
    clicks.push({
        url: url,
        timestamp: new Date().toISOString()
    });
    localStorage.setItem('article_clicks', JSON.stringify(clicks.slice(-100))); // Keep last 100 clicks
}

// Share functionality
function shareArticle() {
    if (navigator.share) {
        navigator.share({
            title: document.title,
            text: document.querySelector('meta[name="description"]')?.content || '',
            url: window.location.href
        }).catch(err => console.log('Error sharing:', err));
    } else {
        // Fallback: copy to clipboard
        navigator.clipboard.writeText(window.location.href).then(() => {
            showNotification('Article link copied to clipboard!');
        }).catch(() => {
            showNotification('Unable to copy link. Please copy manually.');
        });
    }
}

// Bookmark functionality
function bookmarkArticle() {
    const articleId = document.querySelector('[data-article-id]')?.dataset.articleId;
    if (!articleId) return;

    const bookmarks = JSON.parse(localStorage.getItem('bookmarks') || '[]');
    
    if (bookmarks.includes(articleId)) {
        bookmarks.splice(bookmarks.indexOf(articleId), 1);
        showNotification('Article removed from bookmarks');
    } else {
        bookmarks.push(articleId);
        showNotification('Article bookmarked!');
    }
    
    localStorage.setItem('bookmarks', JSON.stringify(bookmarks));
    updateBookmarkButton(articleId, bookmarks.includes(articleId));
}

// Update bookmark button state
function updateBookmarkButton(articleId, isBookmarked) {
    const button = document.querySelector('[data-article-id="' + articleId + '"]');
    if (button) {
        const icon = button.querySelector('i');
        if (isBookmarked) {
            icon.classList.remove('far');
            icon.classList.add('fas');
            button.classList.add('text-primary');
        } else {
            icon.classList.remove('fas');
            icon.classList.add('far');
            button.classList.remove('text-primary');
        }
    }
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 z-50 p-4 rounded-lg shadow-lg ${
        type === 'error' ? 'bg-red-500 text-white' : 
        type === 'success' ? 'bg-green-500 text-white' : 
        'bg-blue-500 text-white'
    }`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Auto-refresh functionality
function initializeAutoRefresh() {
    // Simple auto-refresh without API calls for now
    console.log('Auto-refresh initialized');
}

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + K for search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.getElementById('search-input');
        if (searchInput) {
            searchInput.focus();
        }
    }
    
    // Escape to close mobile menu
    if (e.key === 'Escape') {
        const mobileMenu = document.getElementById('mobile-menu');
        if (mobileMenu && mobileMenu.classList.contains('open')) {
            mobileMenu.classList.remove('open');
            document.body.style.overflow = 'auto';
        }
    }
});

// Performance monitoring
function initializePerformanceMonitoring() {
    // Monitor page load time
    window.addEventListener('load', function() {
        const loadTime = performance.timing.loadEventEnd - performance.timing.navigationStart;
        console.log('Page load time:', loadTime + 'ms');
        
        // Send to analytics if available
        if (typeof gtag !== 'undefined') {
            gtag('event', 'page_load_time', {
                'value': loadTime
            });
        }
    });
}

// Initialize performance monitoring
initializePerformanceMonitoring();

// Initialize auto-refresh
initializeAutoRefresh();
