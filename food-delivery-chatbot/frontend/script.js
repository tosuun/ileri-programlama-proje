const chatWindow = document.getElementById('chat-window');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const ordersTableBody = document.getElementById('orders-table-body');
const refreshBtn = document.getElementById('refresh-btn');

// Generate a random session ID
const sessionId = 'session-' + Math.random().toString(36).substr(2, 9);

// Chat Logic
sendBtn.addEventListener('click', sendMessage);
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
});

async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    addMessage(text, 'user-message');
    userInput.value = '';

    // Determine intent based on simple keywords (Simulator logic)
    // In a real scenario, Dialogflow would handle this NLP.
    // Here we construct a payload that mimics what Dialogflow sends to our backend.

    let intentName = 'Default Fallback Intent';
    let parameters = {};

    // Simple regex matching to simulate Dialogflow NLU
    if (text.toLowerCase().includes('takip') || text.toLowerCase().includes('durum')) {
        intentName = 'track.order - context: ongoing-tracking';
        const match = text.match(/\d+/);
        if (match) parameters = { order_id: match[0] };
    } else if (text.toLowerCase().includes('menü') || text.toLowerCase().includes('liste') || text.toLowerCase().includes('neler var')) {
        intentName = 'menu.show';
    } else if (text.toLowerCase().includes('ne kadar') || text.toLowerCase().includes('kaç para') || text.toLowerCase().includes('fiyat')) {
        intentName = 'price.check';
        parameters = { "food-item": [] };
        if (text.toLowerCase().includes("lahmacun")) parameters["food-item"].push("Lahmacun");
        if (text.toLowerCase().includes("kebap")) parameters["food-item"].push("Adana Kebap");
        if (text.toLowerCase().includes("ayran")) parameters["food-item"].push("Ayran");
        if (text.toLowerCase().includes("iskender")) parameters["food-item"].push("İskender");
        if (text.toLowerCase().includes("künefe")) parameters["food-item"].push("Künefe");
    } else if (text.toLowerCase().includes('çıkar') || text.toLowerCase().includes('sil') || text.toLowerCase().includes('iptal et') || text.toLowerCase().includes('kalsın') || text.toLowerCase().includes('istemiyorum')) {
        intentName = 'order.remove - context: ongoing-order';
        parameters = { "food-item": [] };
        
        // Removal logic simulator
        const menuMap = {
            "lahmacun": "Lahmacun",
            "kebap": "Adana Kebap",
            "adana": "Adana Kebap",
            "urfa": "Urfa Kebap",
            "ayran": "Ayran",
            "iskender": "İskender",
            "künefe": "Künefe",
            "çiğ köfte": "Çiğ Köfte Dürüm",
            "mercimek": "Mercimek Çorbası",
            "kola": "Kola",
            "su": "Su",
            "şalgam": "Şalgam",
            "çay": "Çay"
        };

        for (const [key, value] of Object.entries(menuMap)) {
            if (text.toLowerCase().includes(key)) {
                parameters["food-item"].push(value);
            }
        }

    } else if (text.toLowerCase().includes('ekle') || text.toLowerCase().includes('istiyorum') || text.toLowerCase().includes('alabilir miyim') || text.toLowerCase().includes('isterim') || text.toLowerCase().includes('alayım') || text.toLowerCase().includes('olsun') || text.toLowerCase().includes('canım') || text.toLowerCase().includes('çekti')) {
        intentName = 'order.add - context: ongoing-order';
        
        parameters = { "food-item": [], "number": [] };
        
        // Helper to extract specific quantity for a keyword
        // Matches: "2 lahmacun", "2 tane lahmacun", "lahmacun" (default 1)
        function extractQty(keyword) {
            const regex = new RegExp(`(\\d+)\\s*(?:tane|adet|porsiyon)?\\s*${keyword}`, 'i');
            const match = text.match(regex);
            return match ? parseInt(match[1]) : 1;
        }
        
        // Detailed simulator logic for Turkish menu
        const menuMap = {
            "lahmacun": "Lahmacun",
            "kebap": "Adana Kebap",
            "adana": "Adana Kebap",
            "urfa": "Urfa Kebap",
            "ayran": "Ayran",
            "iskender": "İskender",
            "künefe": "Künefe",
            "çiğ köfte": "Çiğ Köfte Dürüm",
            "mercimek": "Mercimek Çorbası",
            "kola": "Kola",
            "su": "Su",
            "şalgam": "Şalgam",
            "çay": "Çay",
            "lahmacın": "Lahmacun",
            "iskndr": "İskender",
            "kolaa": "Kola"
        };

        for (const [key, value] of Object.entries(menuMap)) {
            if (text.toLowerCase().includes(key)) {
                parameters["food-item"].push(value);
                parameters["number"].push(extractQty(key));
            }
        }

        // Fallback default
        if (parameters["food-item"].length === 0) {
             // Do NOT add default lahmacun. Send empty parameters so backend can ask "What do you want?"
             // parameters["food-item"].push("Lahmacun");
             // parameters["number"].push(1);
        }

    } else if (text.toLowerCase().includes('tamamla') || text.toLowerCase().includes('bitir') || text.toLowerCase().includes('sipariş ver') || text.toLowerCase().includes('oluştur') || text.toLowerCase().includes('hazırla')) {
        intentName = 'order.complete - context: ongoing-order';
    } else if (text.toLowerCase().includes('iptal') || text.toLowerCase().includes('vazgeç')) {
        intentName = 'order.cancel';
    }

    // If we can't determine intent locally, we can't easily test the backend logic 
    // because the backend expects a specific Dialogflow payload structure.
    // So for this "Simulator", we will send a constructed payload.

    const payload = {
        queryResult: {
            queryText: text,
            intent: { displayName: intentName },
            parameters: parameters,
            outputContexts: [{ name: `projects/newagent-123/agent/sessions/${sessionId}/contexts/ongoing-order` }]
        }
    };

    try {
        const response = await fetch('http://127.0.0.1:8000/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await response.json();
        addMessage(data.fulfillmentText, 'bot-message');

        // Auto-refresh orders if order was completed
        if (intentName === 'order.complete - context: ongoing-order') {
            fetchOrders();
        }
    } catch (error) {
        addMessage('Sunucuya bağlanırken hata oluştu.', 'bot-message');
        console.error(error);
    }
}

function addMessage(text, className) {
    const div = document.createElement('div');
    div.className = `message ${className}`;
    div.textContent = text;
    chatWindow.appendChild(div);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

// Kitchen View Logic
async function fetchOrders() {
    try {
        const response = await fetch('http://127.0.0.1:8000/orders');
        const orders = await response.json();
        renderOrders(orders);
    } catch (error) {
        console.error('Error fetching orders:', error);
    }
}

function renderOrders(orders) {
    ordersTableBody.innerHTML = '';
    orders.forEach(order => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${order.order_id}</td>
            <td>${order.total_price} TL</td>
            <td>${order.status}</td>
            <td>
                <button class="status-btn" onclick="updateStatus(${order.order_id}, 'Yolda')">🛵 Yola Çıkar</button>
                <button class="status-btn" onclick="updateStatus(${order.order_id}, 'Teslim Edildi')">✅ Teslim Et</button>
                <button class="status-btn" style="background-color: #d32f2f;" onclick="deleteOrder(${order.order_id})">🗑️ Sil</button>
            </td>
        `;
        ordersTableBody.appendChild(tr);
    });
}

async function updateStatus(orderId, status) {
    await fetch('http://127.0.0.1:8000/update_status', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ order_id: orderId, status: status })
    });
    fetchOrders(); // Refresh table
}

async function deleteOrder(orderId) {
    if(!confirm(orderId + " numaralı siparişi silmek istediğinize emin misiniz?")) return;
    
    await fetch('http://127.0.0.1:8000/delete_order', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ order_id: orderId })
    });
    fetchOrders(); // Refresh table
}

refreshBtn.addEventListener('click', fetchOrders);

// Initial fetch
fetchOrders();
