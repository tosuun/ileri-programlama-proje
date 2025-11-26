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
    } else if (text.toLowerCase().includes('ekle') || text.toLowerCase().includes('istiyorum') || text.toLowerCase().includes('alabilir miyim')) {
        intentName = 'order.add - context: ongoing-order';
        // Simplified parsing: assumes format "2 samosa"
        // This is a very basic simulation.
        parameters = { "food-item": ["Samosa"], "number": [2] };
        // For a better simulation, we'd need more complex parsing or just hardcode for demo.
        if (text.toLowerCase().includes("samosa")) parameters = { "food-item": ["Samosa"], "number": [1] };
        if (text.toLowerCase().includes("pizza")) parameters = { "food-item": ["Pizza"], "number": [1] };
    } else if (text.toLowerCase().includes('tamamla') || text.toLowerCase().includes('bitir') || text.toLowerCase().includes('sipariş ver')) {
        intentName = 'order.complete - context: ongoing-order';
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
        `;
        ordersTableBody.appendChild(tr);
    });
}

refreshBtn.addEventListener('click', fetchOrders);

// Initial fetch
fetchOrders();
