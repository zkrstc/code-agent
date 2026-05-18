// Shopping Site JavaScript

const API_BASE_URL = 'http://localhost:5000/api';

// Global state
let products = [];
let categories = [];
let cart = [];

// Initialize the app
document.addEventListener('DOMContentLoaded', function() {
    loadCategories();
    loadProducts();
    setupEventListeners();
    updateCartUI();
});

// Setup event listeners
function setupEventListeners() {
    // Cart button
    document.getElementById('cart-btn').addEventListener('click', openCart);
    
    // Category filter
    document.getElementById('category-filter').addEventListener('change', filterProducts);
    
    // Checkout form
    document.getElementById('checkout-form').addEventListener('submit', handleCheckout);
    
    // Close modals on backdrop click
    document.getElementById('cart-modal').addEventListener('click', function(e) {
        if (e.target === this) closeCart();
    });
    
    document.getElementById('checkout-modal').addEventListener('click', function(e) {
        if (e.target === this) closeCheckout();
    });
    
    document.getElementById('success-modal').addEventListener('click', function(e) {
        if (e.target === this) closeSuccess();
    });
}

// Load categories from API
async function loadCategories() {
    try {
        const response = await fetch(`${API_BASE_URL}/categories`);
        categories = await response.json();
        renderCategories();
        populateCategoryFilter();
    } catch (error) {
        console.error('Error loading categories:', error);
        showToast('加载分类失败', 'error');
    }
}

// Load products from API
async function loadProducts(category = null) {
    try {
        let url = `${API_BASE_URL}/products`;
        if (category) {
            url += `?category=${category}`;
        }
        
        const response = await fetch(url);
        products = await response.json();
        renderProducts(products);
    } catch (error) {
        console.error('Error loading products:', error);
        showToast('加载商品失败', 'error');
    }
}

// Render categories
function renderCategories() {
    const container = document.getElementById('categories');
    const categoryIcons = {
        'Electronics': 'fa-laptop',
        'Fashion': 'fa-tshirt',
        'Home': 'fa-home'
    };
    
    container.innerHTML = categories.map(category => `
        <div class="category-card" onclick="filterByCategory('${category}')">
            <i class="fas ${categoryIcons[category] || 'fa-box'} category-icon"></i>
            <h3 class="font-semibold">${getCategoryName(category)}</h3>
        </div>
    `).join('');
}

// Populate category filter dropdown
function populateCategoryFilter() {
    const filter = document.getElementById('category-filter');
    categories.forEach(category => {
        const option = document.createElement('option');
        option.value = category;
        option.textContent = getCategoryName(category);
        filter.appendChild(option);
    });
}

// Get category name in Chinese
function getCategoryName(category) {
    const names = {
        'Electronics': '电子产品',
        'Fashion': '时尚服饰',
        'Home': '家居用品'
    };
    return names[category] || category;
}

// Render products
function renderProducts(productsToRender) {
    const container = document.getElementById('products-grid');
    
    if (productsToRender.length === 0) {
        container.innerHTML = `
            <div class="col-span-full text-center py-12">
                <i class="fas fa-box-open text-6xl text-gray-300 mb-4"></i>
                <p class="text-gray-500 text-lg">暂无商品</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = productsToRender.map(product => `
        <div class="product-card">
            <div class="relative overflow-hidden">
                <img src="${product.image_url}" alt="${product.name}" class="product-image">
                ${product.stock < 10 ? '<div class="product-badge">库存紧张</div>' : ''}
            </div>
            <div class="p-4">
                <h3 class="font-semibold text-lg mb-2 text-gray-900">${product.name}</h3>
                <p class="text-gray-600 text-sm mb-3 line-clamp-2">${product.description}</p>
                <div class="flex items-center justify-between mb-3">
                    <span class="price">¥${product.price}</span>
                    <span class="${product.stock < 10 ? 'stock-low' : 'stock-good'}">
                        库存: ${product.stock}
                    </span>
                </div>
                <button 
                    onclick="addToCart(${product.id})" 
                    class="btn-primary w-full"
                    ${product.stock === 0 ? 'disabled' : ''}
                >
                    <i class="fas fa-cart-plus mr-2"></i>
                    ${product.stock === 0 ? '缺货' : '加入购物车'}
                </button>
            </div>
        </div>
    `).join('');
}

// Filter products by category
function filterByCategory(category) {
    document.getElementById('category-filter').value = category;
    filterProducts();
    scrollToProducts();
}

// Filter products
function filterProducts() {
    const selectedCategory = document.getElementById('category-filter').value;
    loadProducts(selectedCategory);
}

// Add product to cart
function addToCart(productId) {
    const product = products.find(p => p.id === productId);
    if (!product || product.stock === 0) return;
    
    const existingItem = cart.find(item => item.product_id === productId);
    
    if (existingItem) {
        if (existingItem.quantity < product.stock) {
            existingItem.quantity++;
            showToast(`${product.name} 数量已更新`, 'success');
        } else {
            showToast('库存不足', 'error');
            return;
        }
    } else {
        cart.push({
            product_id: productId,
            quantity: 1,
            product: product
        });
        showToast(`${product.name} 已加入购物车`, 'success');
    }
    
    updateCartUI();
}

// Update cart UI
function updateCartUI() {
    const cartCount = document.getElementById('cart-count');
    const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0);
    cartCount.textContent = totalItems;
    cartCount.style.display = totalItems > 0 ? 'flex' : 'none';
}

// Open cart modal
function openCart() {
    renderCartItems();
    document.getElementById('cart-modal').classList.remove('hidden');
}

// Close cart modal
function closeCart() {
    document.getElementById('cart-modal').classList.add('hidden');
}

// Render cart items
function renderCartItems() {
    const container = document.getElementById('cart-items');
    
    if (cart.length === 0) {
        container.innerHTML = `
            <div class="text-center py-8">
                <i class="fas fa-shopping-cart text-4xl text-gray-300 mb-4"></i>
                <p class="text-gray-500">购物车是空的</p>
            </div>
        `;
        updateCartTotal();
        return;
    }
    
    container.innerHTML = cart.map(item => `
        <div class="cart-item">
            <div class="flex items-center space-x-4">
                <img src="${item.product.image_url}" alt="${item.product.name}" class="cart-item-image">
                <div class="flex-1">
                    <h4 class="font-semibold">${item.product.name}</h4>
                    <p class="text-gray-600">¥${item.product.price}</p>
                </div>
                <div class="quantity-selector">
                    <button class="quantity-btn" onclick="updateQuantity(${item.product_id}, -1)">-</button>
                    <input type="number" class="quantity-input" value="${item.quantity}" readonly>
                    <button class="quantity-btn" onclick="updateQuantity(${item.product_id}, 1)">+</button>
                </div>
                <button onclick="removeFromCart(${item.product_id})" class="text-red-500 hover:text-red-700">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        </div>
    `).join('');
    
    updateCartTotal();
}

// Update cart total
function updateCartTotal() {
    const total = cart.reduce((sum, item) => sum + (item.product.price * item.quantity), 0);
    document.getElementById('cart-total').textContent = `¥${total.toFixed(2)}`;
}

// Update item quantity
function updateQuantity(productId, change) {
    const item = cart.find(item => item.product_id === productId);
    if (!item) return;
    
    const newQuantity = item.quantity + change;
    
    if (newQuantity <= 0) {
        removeFromCart(productId);
    } else if (newQuantity <= item.product.stock) {
        item.quantity = newQuantity;
        renderCartItems();
    } else {
        showToast('库存不足', 'error');
    }
}

// Remove item from cart
function removeFromCart(productId) {
    cart = cart.filter(item => item.product_id !== productId);
    renderCartItems();
    updateCartUI();
    showToast('商品已从购物车移除', 'success');
}

// Open checkout modal
function checkout() {
    if (cart.length === 0) {
        showToast('购物车是空的', 'error');
        return;
    }
    
    closeCart();
    document.getElementById('checkout-modal').classList.remove('hidden');
}

// Close checkout modal
function closeCheckout() {
    document.getElementById('checkout-modal').classList.add('hidden');
    document.getElementById('checkout-form').reset();
}

// Handle checkout form submission
async function handleCheckout(e) {
    e.preventDefault();
    
    const name = document.getElementById('customer-name').value;
    const email = document.getElementById('customer-email').value;
    
    const orderData = {
        customer: {
            name: name,
            email: email
        },
        items: cart.map(item => ({
            product_id: item.product_id,
            quantity: item.quantity
        }))
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/orders`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(orderData)
        });
        
        if (response.ok) {
            const order = await response.json();
            closeCheckout();
            showSuccess(order.order_id);
            cart = [];
            updateCartUI();
            loadProducts(); // Reload products to update stock
        } else {
            const error = await response.json();
            showToast(error.error || '订单提交失败', 'error');
        }
    } catch (error) {
        console.error('Error creating order:', error);
        showToast('订单提交失败', 'error');
    }
}

// Show success modal
function showSuccess(orderId) {
    document.getElementById('order-id').textContent = `订单号: #${orderId}`;
    document.getElementById('success-modal').classList.remove('hidden');
}

// Close success modal
function closeSuccess() {
    document.getElementById('success-modal').classList.add('hidden');
}

// Show toast notification
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <div class="flex items-center">
            <i class="fas ${type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle'} mr-2"></i>
            <span>${message}</span>
        </div>
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideInRight 0.3s ease-out reverse';
        setTimeout(() => {
            document.body.removeChild(toast);
        }, 300);
    }, 3000);
}

// Scroll to products section
function scrollToProducts() {
    document.getElementById('products').scrollIntoView({ 
        behavior: 'smooth' 
    });
}

// Mobile menu toggle (if needed)
document.getElementById('mobile-menu-btn')?.addEventListener('click', function() {
    // Implement mobile menu functionality if needed
    showToast('移动端菜单功能开发中', 'success');
});

// Search functionality (bonus feature)
function addSearchFunctionality() {
    const searchContainer = document.createElement('div');
    searchContainer.className = 'search-container mb-8';
    searchContainer.innerHTML = `
        <input type="text" class="search-input" placeholder="搜索商品..." id="search-input">
        <button class="search-btn" onclick="searchProducts()">
            <i class="fas fa-search"></i>
        </button>
    `;
    
    const productsSection = document.querySelector('#products .max-w-7xl');
    productsSection.insertBefore(searchContainer, productsSection.firstChild);
    
    document.getElementById('search-input').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchProducts();
        }
    });
}

// Search products
function searchProducts() {
    const searchTerm = document.getElementById('search-input').value.toLowerCase();
    
    if (!searchTerm) {
        renderProducts(products);
        return;
    }
    
    const filteredProducts = products.filter(product => 
        product.name.toLowerCase().includes(searchTerm) ||
        product.description.toLowerCase().includes(searchTerm)
    );
    
    renderProducts(filteredProducts);
}

// Initialize search functionality
addSearchFunctionality();