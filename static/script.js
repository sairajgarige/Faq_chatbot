document.addEventListener('DOMContentLoaded', function() {
    const chatWindow = document.getElementById('chat-window');
    const userInput = document.getElementById('user-input');
    const sendButton = document.getElementById('send-button');
    const methodSelect = document.getElementById('method-select');

    // Function to add message to chat
    function addMessage(message, isUser = false, debugInfo = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;

        const messageText = document.createElement('div');
        messageText.textContent = message;
        messageDiv.appendChild(messageText);

        if (debugInfo) {
            const debugDiv = document.createElement('div');
            debugDiv.className = 'debug-info';
            debugDiv.textContent = debugInfo;
            messageDiv.appendChild(debugDiv);
        }

        chatWindow.appendChild(messageDiv);
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }

    // Function to send message
    async function sendMessage() {
        const message = userInput.value.trim();
        if (!message) return;

        const method = methodSelect.value;

        // Add user message to chat
        addMessage(message, true);
        userInput.value = '';

        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    method: method
                })
            });

            const data = await response.json();

            if (response.ok) {
                let debugInfo = null;
                if (data.similarity !== undefined && data.matching_question) {
                    debugInfo = `Similarity: ${(data.similarity * 100).toFixed(2)}% | Matched: ${data.matching_question}`;
                }
                addMessage(data.response, false, debugInfo);
            } else {
                addMessage('Error: ' + data.error, false);
            }
        } catch (error) {
            addMessage('Error: Unable to connect to server', false);
        }
    }

    // Event listeners
    sendButton.addEventListener('click', sendMessage);

    userInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });

    // Initial bot message
    addMessage('Hello! I\'m your FAQ chatbot. Ask me anything about AI, machine learning, or related topics.');
});