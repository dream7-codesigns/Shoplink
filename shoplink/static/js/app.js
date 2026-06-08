// Shoplink Frontend JavaScript

let currentUser = null;
let cart = [];
let products = [];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadProducts();
    loadFlashSales();
    loadTrending();
    loadTopDeals();
    loadPromoProducts();
    setupEventListeners();
    startTimer();
});

function setupEventListeners() {
    // Search
    const searchInput = document.getElementById('searchInput');
    searchInput.addEventListener('input', handleSearch);
    
    // Filters
    document.getElementById('categoryFilter').addEventListener('change', filterProducts);
    document.getElementById('sortFilter').addEventListener('change', filterProducts);
    
    // Account
    document.getElementById('accountLink').addEventListener('click', (e) => {
        e.preventDefault();
        if (currentUser) {
            showCart();
        } else {
            showModal('loginModal');
        }
    });
    
    // Cart
    document.getElementById('cartLink').addEventListener('click', (e) => {
        e.preventDefault();
        showCart();
    });
    
    // Forms
    document.getElementById('loginForm').addEventListener('submit', handleLogin);
    document.getElementById('registerForm').addEventListener('submit', handleRegister);
}

// Load Products
async function loadProducts() {
    try {
        const response = await fetch('/api/products');
        products = await response.json();
        
        // Render to main grid
        renderProducts(products);
        
        // Build category grid
        buildCategoryGrid();
    } catch (error) {
        console.error('Error loading products:', error);
    }
}

function buildCategoryGrid() {
    const categoryIcons = {
        'Electronics': 'fa-mobile-alt',
        'Fashion': 'fa-tshirt',
        'Home & Kitchen': 'fa-couch',
        'Beauty': 'fa-spa',
        'Sports': 'fa-running',
        'Supermarket': 'fa-shopping-basket',
        'Baby & Kids': 'fa-baby',
        'Automotive': 'fa-car',
        'Books': 'fa-book',
        'Office': 'fa-briefcase',
        'Pet Supplies': 'fa-paw'
    };
    
    const categories = [...new Set(products.map(p => p.category))];
    const grid = document.getElementById('categoryGrid');
    
    categories.forEach(cat => {
        const icon = categoryIcons[cat] || 'fa-box';
        const item = document.createElement('div');
        item.className = 'category-grid-item';
        item.innerHTML = `
            <div class="cat-icon"><i class="fas ${icon}"></i></div>
            <span>${cat}</span>
        `;
        item.addEventListener('click', () => filterByCategory(cat));
        grid.appendChild(item);
    });
    
    // Also populate category filter dropdown
    const filter = document.getElementById('categoryFilter');
    categories.forEach(cat => {
        const option = document.createElement('option');
        option.value = cat;
        option.textContent = cat;
        filter.appendChild(option);
    });
}

function filterByCategory(category) {
    document.getElementById('categoryFilter').value = category;
    filterProducts();
    document.getElementById('productsGrid').scrollIntoView({behavior: 'smooth'});
}

// Load Flash Sales
async function loadFlashSales() {
    try {
        const response = await fetch('/api/flash-sales');
        const sales = await response.json();
        renderFlashSales(sales);
    } catch (error) {
        console.error('Error loading flash sales:', error);
    }
}

function renderFlashSales(sales) {
    const container = document.getElementById('flashProducts');
    if (!sales || !sales.length) {
        container.innerHTML = '<p style="padding: 20px; color: #999;">No flash sales available</p>';
        return;
    }
    
    container.innerHTML = sales.map(sale => createProductCard(sale.product, sale.sale_price, sale.discount, sale.stock_remaining)).join('');
}

// Load Trending
async function loadTrending() {
    try {
        const response = await fetch('/api/trending');
        const trending = await response.json();
        renderTrending(trending);
    } catch (error) {
        console.error('Error loading trending:', error);
    }
}

function renderTrending(trending) {
    const grid = document.getElementById('trendingGrid');
    grid.innerHTML = trending.map(p => createProductCard(p)).join('');
}

// Load Top Deals
async function loadTopDeals() {
    try {
        const response = await fetch('/api/products');
        const allProducts = await response.json();
        // Sort by rating to get "top deals"
        const topDeals = allProducts.sort((a, b) => b.rating - a.rating).slice(0, 10);
        
        const grid = document.getElementById('topDeals');
        grid.innerHTML = topDeals.map(p => createProductCard(p)).join('');
    } catch (error) {
        console.error('Error loading top deals:', error);
    }
}

// Load Promo Products
async function loadPromoProducts() {
    const container = document.getElementById('promoCategories');
    const promoIcons = [
        {icon: 'fa-headphones', name: 'Phone Accessories'},
        {icon: 'fa-utensils', name: 'Kitchen'},
        {icon: 'fa-paint-brush', name: 'Beauty'},
        {icon: 'fa-tshirt', name: "Men's"},
        {icon: 'fa-female', name: "Women's"},
        {icon: 'fa-shoe-prints', name: 'Shoes'},
        {icon: 'fa-bed', name: 'Bedding'},
        {icon: 'fa-gem', name: 'Decor'}
    ];
    
    container.innerHTML = promoIcons.map(p => `
        <div class="promo-cat">
            <div class="cat-icon"><i class="fas ${p.icon}"></i></div>
            <span>${p.name}</span>
        </div>
    `).join('');
    
    // Load promo products
    const promoGrid = document.getElementById('promoProducts');
    promoGrid.innerHTML = products.slice(0, 8).map(p => createProductCard(p)).join('');
}

// Create Product Card - Exact Jumia Style
function createProductCard(product, salePrice = null, discount = null, stockLeft = null) {
    const price = salePrice || product.price;
    const originalPrice = product.price * 1.2;
    const discountPercent = discount || Math.round((1 - price / originalPrice) * 100);
    const stock = stockLeft || Math.floor(Math.random() * 50) + 5;
    
    return `
        <div class="product-card" onclick="addToCart('${product.id}')">
            <img src="${product.image}" alt="${product.name}" class="product-image" onerror="this.src='https://via.placeholder.com/200x180?text=Product'">
            <div class="product-name">${product.name}</div>
            <div class="product-price">KSh ${formatPrice(price)}</div>
            <div class="product-discount">
                <span class="original-price">KSh ${formatPrice(originalPrice)}</span>
                <span class="discount-badge">-${discountPercent}%</span>
            </div>
            ${stockLeft !== null ? `<div class="items-left">${stock} items left</div>` : ''}
        </div>
    `;
}

function formatPrice(price) {
    return Math.round(price).toLocaleString();
}

// Filter Products
function filterProducts() {
    const category = document.getElementById('categoryFilter').value;
    const sortBy = document.getElementById('sortFilter').value;
    
    let filtered = category === 'All' ? [...products] : products.filter(p => p.category === category);
    
    filtered.sort((a, b) => {
        if (sortBy === 'price') return a.price - b.price;
        if (sortBy === 'rating') return b.rating - a.rating;
        return a.name.localeCompare(b.name);
    });
    
    renderProducts(filtered);
}

function renderProducts(productsToRender) {
    const grid = document.getElementById('productsGrid');
    grid.innerHTML = productsToRender.map(p => createProductCard(p)).join('');
}

// Search
async function handleSearch(e) {
    const query = e.target.value;
    if (query.length < 2) return;
    
    try {
        const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
        const data = await response.json();
        
        if (data.results && data.results.length) {
            renderProducts(data.results);
        }
    } catch (error) {
        console.error('Search error:', error);
    }
}

// Auth
async function handleLogin(e) {
    e.preventDefault();
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        if (response.ok) {
            currentUser = data.user;
            hideModal('loginModal');
            alert('Login successful!');
        } else {
            alert(data.error || 'Login failed');
        }
    } catch (error) {
        alert('Login error: ' + error.message);
    }
}

async function handleRegister(e) {
    e.preventDefault();
    const username = document.getElementById('regUsername').value;
    const email = document.getElementById('regEmail').value;
    const password = document.getElementById('regPassword').value;
    
    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, email, password })
        });
        
        const data = await response.json();
        if (response.ok) {
            currentUser = data.user;
            hideModal('registerModal');
            alert('Registration successful!');
        } else {
            alert(data.error || 'Registration failed');
        }
    } catch (error) {
        alert('Registration error: ' + error.message);
    }
}

// Cart Functions
function showCart() {
    renderCart();
    showModal('cartModal');
}

function renderCart() {
    const container = document.getElementById('cartItems');
    const totalEl = document.getElementById('cartTotal');
    
    if (!cart.length) {
        container.innerHTML = '<p class="empty-cart">Your cart is empty</p>';
        totalEl.textContent = 'KSh 0';
        return;
    }
    
    let total = 0;
    container.innerHTML = cart.map((item, index) => {
        total += item.price * item.quantity;
        return `
            <div class="cart-item">
                <img src="${item.image}" alt="${item.name}" class="cart-item-image" onerror="this.src='https://via.placeholder.com/70'">
                <div class="cart-item-details">
                    <div class="cart-item-name">${item.name}</div>
                    <div class="cart-item-price">KSh ${formatPrice(item.price)}</div>
                    <div class="cart-item-qty">
                        <button onclick="updateQuantity(${index}, -1)">-</button>
                        <span>${item.quantity}</span>
                        <button onclick="updateQuantity(${index}, 1)">+</button>
                    </div>
                </div>
            </div>
        `;
    }).join('');
    
    totalEl.textContent = `KSh ${formatPrice(total)}`;
}

function updateQuantity(index, delta) {
    cart[index].quantity += delta;
    if (cart[index].quantity <= 0) {
        cart.splice(index, 1);
    }
    renderCart();
    updateCartCount();
}

function addToCart(productId) {
    const product = products.find(p => p.id === productId);
    if (!product) return;
    
    if (!currentUser) {
        showModal('loginModal');
        return;
    }
    
    const existing = cart.find(item => item.id === product.id);
    if (existing) {
        existing.quantity++;
    } else {
        cart.push({ ...product, quantity: 1 });
    }
    updateCartCount();
    alert('Added to cart!');
}

function updateCartCount() {
    const count = cart.reduce((sum, item) => sum + item.quantity, 0);
    document.getElementById('cartCount').textContent = count;
}

function checkout() {
    if (!cart.length) {
        alert('Your cart is empty');
        return;
    }
    window.location.href = '/cart';
}

// Modal
function showModal(modalId) {
    document.getElementById(modalId).classList.add('active');
}

function hideModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

// Timer
function startTimer() {
    let hours = 2, mins = 45, secs = 30;
    
    setInterval(() => {
        secs--;
        if (secs < 0) {
            secs = 59;
            mins--;
        }
        if (mins < 0) {
            mins = 59;
            hours--;
        }
        if (hours < 0) {
            hours = 2;
            mins = 45;
            secs = 30;
        }
        
        document.getElementById('timerHours').textContent = hours.toString().padStart(2, '0');
        document.getElementById('timerMins').textContent = mins.toString().padStart(2, '0');
        document.getElementById('timerSecs').textContent = secs.toString().padStart(2, '0');
    }, 1000);
}
