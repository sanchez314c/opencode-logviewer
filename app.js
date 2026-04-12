// Global variables
let allConversations = [];
let currentFilter = 'all';
let currentSearch = '';

// DOM elements
const conversationList = document.getElementById('conversation-list');
const conversationView = document.getElementById('conversation-view');
const searchInput = document.getElementById('search-input');
const dateFilter = document.getElementById('date-filter');
const refreshBtn = document.getElementById('refresh-btn');
const currentDateDisplay = document.getElementById('current-date');

// Set current date in footer
currentDateDisplay.textContent = new Date().toLocaleDateString();

// Initialize the application
document.addEventListener('DOMContentLoaded', init);

function init() {
    // Set up event listeners
    searchInput.addEventListener('input', handleSearch);
    dateFilter.addEventListener('change', handleDateFilter);
    refreshBtn.addEventListener('click', refreshData);
    
    // Load the conversation data
    loadConversationData();
}

async function loadConversationData() {
    try {
        showLoadingState();
        
        // Fetch the index file
        const response = await fetch('data/index.json');
        if (!response.ok) {
            throw new Error('Failed to load conversation data');
        }
        
        allConversations = await response.json();
        
        // Extract unique dates for the filter
        populateDateFilter(allConversations);
        
        // Sort conversations by date (newest first)
        allConversations.sort((a, b) => b.created_timestamp - a.created_timestamp);
        
        // Display the conversations
        renderConversationList();
    } catch (error) {
        showErrorState(error);
    }
}

function populateDateFilter(conversations) {
    // Clear existing options (except "All dates")
    while (dateFilter.options.length > 1) {
        dateFilter.remove(1);
    }
    
    // Extract unique dates
    const uniqueDates = [...new Set(conversations.map(convo => convo.created_date))];
    uniqueDates.sort((a, b) => new Date(b) - new Date(a)); // Newest first
    
    // Add options for each date
    uniqueDates.forEach(date => {
        const option = document.createElement('option');
        option.value = date;
        option.textContent = date;
        dateFilter.appendChild(option);
    });
}

function renderConversationList() {
    // Clear the existing list
    conversationList.innerHTML = '';
    
    // Filter conversations
    const filteredConversations = filterConversations();
    
    if (filteredConversations.length === 0) {
        conversationList.innerHTML = '<div class="no-results">No conversations found</div>';
        return;
    }
    
    // Create a document fragment for better performance
    const fragment = document.createDocumentFragment();
    
    // Add each conversation to the list
    filteredConversations.forEach(convo => {
        const item = document.createElement('div');
        item.className = 'conversation-item';
        item.dataset.path = convo.file_path;
        
        const title = document.createElement('div');
        title.className = 'conversation-title';
        title.textContent = convo.title;
        
        const date = document.createElement('div');
        date.className = 'conversation-date';
        date.textContent = new Date(convo.created_timestamp).toLocaleString();
        
        item.appendChild(title);
        item.appendChild(date);
        
        // Add click event to load the conversation
        item.addEventListener('click', () => loadConversation(convo.file_path));
        
        fragment.appendChild(item);
    });
    
    conversationList.appendChild(fragment);
}

function filterConversations() {
    return allConversations.filter(convo => {
        // Filter by date
        const dateMatch = currentFilter === 'all' || convo.created_date === currentFilter;

        // Filter by search term (currentSearch is already lowercased by handleSearch)
        const searchMatch = currentSearch === '' ||
            (convo.title || '').toLowerCase().includes(currentSearch) ||
            (convo.first_message && convo.first_message.toLowerCase().includes(currentSearch));

        return dateMatch && searchMatch;
    });
}

async function loadConversation(filePath) {
    try {
        // Show loading state
        conversationView.innerHTML = '<div class="loading">Loading conversation...</div>';

        // Guard against path traversal — reject paths with '..' segments or absolute paths
        if (!filePath || filePath.includes('..') || filePath.startsWith('/')) {
            throw new Error('Invalid conversation path');
        }

        // Update active class
        const items = conversationList.querySelectorAll('.conversation-item');
        items.forEach(item => {
            if (item.dataset.path === filePath) {
                item.classList.add('active');
            } else {
                item.classList.remove('active');
            }
        });

        // Fetch the conversation data
        const response = await fetch('data/' + filePath);
        if (!response.ok) {
            throw new Error('Failed to load conversation');
        }
        
        const conversation = await response.json();
        
        // Render the conversation
        renderConversation(conversation);
    } catch (error) {
        const errContainer = document.createElement('div');
        errContainer.className = 'error';
        errContainer.textContent = 'Error: ' + error.message;
        conversationView.innerHTML = '';
        conversationView.appendChild(errContainer);
    }
}

function renderConversation(conversation) {
    // Clear the view
    conversationView.innerHTML = '';
    
    // Create header
    const header = document.createElement('div');
    header.className = 'conversation-header';
    
    const title = document.createElement('h2');
    title.className = 'conversation-title-main';
    title.textContent = conversation.title;
    
    const date = document.createElement('div');
    date.className = 'conversation-date-main';
    date.textContent = new Date(conversation.created_timestamp).toLocaleString();
    
    const infoBox = document.createElement('div');
    infoBox.className = 'conversation-info';
    // Build info box using DOM methods to avoid injecting unsanitized field values
    const infoDirectory = document.createElement('span');
    infoDirectory.innerHTML = '<strong>Directory:</strong> ';
    infoDirectory.appendChild(document.createTextNode(conversation.directory || 'N/A'));
    const infoBreak1 = document.createElement('br');
    const infoSessionId = document.createElement('span');
    infoSessionId.innerHTML = '<strong>Session ID:</strong> ';
    infoSessionId.appendChild(document.createTextNode((conversation.session_id || '').substring(0, 12) + '...'));
    const infoBreak2 = document.createElement('br');
    const infoMessages = document.createElement('span');
    infoMessages.innerHTML = '<strong>Messages:</strong> ';
    infoMessages.appendChild(document.createTextNode(String(conversation.messages.length)));
    infoBox.appendChild(infoDirectory);
    infoBox.appendChild(infoBreak1);
    infoBox.appendChild(infoSessionId);
    infoBox.appendChild(infoBreak2);
    infoBox.appendChild(infoMessages);
    
    header.appendChild(title);
    header.appendChild(date);
    header.appendChild(infoBox);
    
    // Create message container first so controls can reference it safely
    const messagesContainer = document.createElement('div');
    messagesContainer.className = 'messages-container';

    // Create controls
    const controlsContainer = document.createElement('div');
    controlsContainer.className = 'conversation-controls';

    // Add a button to toggle between compact and expanded view
    const viewToggle = document.createElement('button');
    viewToggle.className = 'view-toggle';
    viewToggle.textContent = 'Toggle Compact View';
    viewToggle.addEventListener('click', () => {
        messagesContainer.classList.toggle('compact-view');
        viewToggle.textContent = messagesContainer.classList.contains('compact-view') ?
            'Show Full View' :
            'Toggle Compact View';
    });

    // Add a button to toggle system messages
    const systemToggle = document.createElement('button');
    systemToggle.className = 'system-toggle';
    systemToggle.textContent = 'Hide System Messages';
    systemToggle.addEventListener('click', () => {
        messagesContainer.classList.toggle('hide-system');
        systemToggle.textContent = messagesContainer.classList.contains('hide-system') ?
            'Show System Messages' :
            'Hide System Messages';
    });

    // Add a button to expand/collapse all messages
    const expandAllToggle = document.createElement('button');
    expandAllToggle.className = 'expand-all-toggle';
    expandAllToggle.textContent = 'Collapse All Messages';
    expandAllToggle.addEventListener('click', () => {
        const allContents = messagesContainer.querySelectorAll('.message-content');
        const allButtons = messagesContainer.querySelectorAll('.toggle-button');

        if (expandAllToggle.textContent === 'Collapse All Messages') {
            allContents.forEach(content => content.classList.add('collapsed'));
            allButtons.forEach(button => button.textContent = 'Expand');
            expandAllToggle.textContent = 'Expand All Messages';
        } else {
            allContents.forEach(content => content.classList.remove('collapsed'));
            allButtons.forEach(button => button.textContent = 'Collapse');
            expandAllToggle.textContent = 'Collapse All Messages';
        }
    });

    controlsContainer.appendChild(viewToggle);
    controlsContainer.appendChild(systemToggle);
    controlsContainer.appendChild(expandAllToggle);

    conversationView.appendChild(header);
    conversationView.appendChild(controlsContainer);
    
    // Normalize timestamps without mutating the original data objects
    const normalizedMessages = conversation.messages.map(msg => {
        if (typeof msg.timestamp !== 'number') {
            return Object.assign({}, msg, { timestamp: new Date(msg.timestamp).getTime() || Date.now() });
        }
        return msg;
    });

    // Sort by timestamp (ascending)
    const sortedMessages = normalizedMessages.slice().sort((a, b) => a.timestamp - b.timestamp);
    
    // Add a timeline
    const timeline = document.createElement('div');
    timeline.className = 'conversation-timeline';
    messagesContainer.appendChild(timeline);
    
    // Create a map of role alternation for easier visual tracking
    let lastRole = null;
    let altCounter = 0;
    
    // Add each message in a thread-like format
    sortedMessages.forEach((message, index) => {
        // Check if role has changed and update counter
        if (message.role !== lastRole) {
            altCounter++;
            lastRole = message.role;
        }
        
        const messageElement = createMessageElement(message, index + 1, altCounter % 2 === 0);
        messagesContainer.appendChild(messageElement);
        
        // Add connector to timeline
        const connector = document.createElement('div');
        connector.className = 'timeline-connector';
        timeline.appendChild(connector);
    });
    
    // Add elements to the view
    conversationView.appendChild(messagesContainer);
    
    // Scroll to the top
    conversationView.scrollTop = 0;
}

function createMessageElement(message, index, isAlt = false) {
    const element = document.createElement('div');
    element.className = `message message-${message.role}`;
    if (isAlt) {
        element.classList.add('alt-message');
    }
    
    // Create header
    const header = document.createElement('div');
    header.className = 'message-header';
    
    const role = document.createElement('span');
    role.className = 'message-role';
    role.textContent = `#${index}: ${message.role.charAt(0).toUpperCase() + message.role.slice(1)}`;
    
    const timestamp = document.createElement('span');
    timestamp.className = 'message-timestamp';
    timestamp.textContent = new Date(message.timestamp).toLocaleString();
    
    header.appendChild(role);
    header.appendChild(timestamp);
    
    // Create content
    const content = document.createElement('div');
    content.className = 'message-content';
    
    // Handle different content types
    if (typeof message.content === 'string') {
        // Legacy format - direct string content
        content.innerHTML = markdownToHtml(message.content);
    } else {
        // New format with structured content
        
        // Add text content if present
        if (message.content.text) {
            const textContent = document.createElement('div');
            textContent.className = 'text-content';
            textContent.innerHTML = markdownToHtml(message.content.text);
            content.appendChild(textContent);
        }
        
        // Add tool calls if present
        if (message.content.tool_calls && message.content.tool_calls.length > 0) {
            const toolCallsContainer = document.createElement('div');
            toolCallsContainer.className = 'tool-calls';
            
            // Add a header for tool calls
            const toolCallsHeader = document.createElement('div');
            toolCallsHeader.className = 'tool-calls-header';
            const toolCallsStrong = document.createElement('strong');
            toolCallsStrong.textContent = 'Tool Calls (' + message.content.tool_calls.length + ')';
            toolCallsHeader.appendChild(toolCallsStrong);
            toolCallsContainer.appendChild(toolCallsHeader);
            
            // Add each tool call
            message.content.tool_calls.forEach((toolCall, idx) => {
                const toolCallElement = document.createElement('div');
                toolCallElement.className = 'tool-call';
                
                const toolName = document.createElement('div');
                toolName.className = 'tool-name';
                toolName.textContent = `Tool: ${toolCall.tool}`;
                
                const toolInput = document.createElement('pre');
                toolInput.className = 'tool-input';
                toolInput.textContent = JSON.stringify(toolCall.input, null, 2);
                
                toolCallElement.appendChild(toolName);
                toolCallElement.appendChild(toolInput);
                
                // Add tool result if available
                if (message.content.tool_results && message.content.tool_results[idx]) {
                    const toolOutput = document.createElement('pre');
                    toolOutput.className = 'tool-output';
                    toolOutput.textContent = message.content.tool_results[idx].output;
                    toolCallElement.appendChild(toolOutput);
                }
                
                toolCallsContainer.appendChild(toolCallElement);
            });
            
            content.appendChild(toolCallsContainer);
        }
        
        // Add reasoning if present
        if (message.content.reasoning) {
            const reasoningContainer = document.createElement('div');
            reasoningContainer.className = 'reasoning';
            
            const reasoningHeader = document.createElement('div');
            reasoningHeader.className = 'reasoning-header';
            const reasoningStrong = document.createElement('strong');
            reasoningStrong.textContent = 'Assistant Reasoning';
            reasoningHeader.appendChild(reasoningStrong);
            reasoningContainer.appendChild(reasoningHeader);
            
            const reasoningContent = document.createElement('div');
            reasoningContent.className = 'reasoning-content';
            reasoningContent.innerHTML = markdownToHtml(message.content.reasoning);
            reasoningContainer.appendChild(reasoningContent);
            
            content.appendChild(reasoningContainer);
        }
    }
    
    // Add collapse/expand functionality
    const toggleButton = document.createElement('button');
    toggleButton.className = 'toggle-button';
    toggleButton.textContent = 'Collapse';
    toggleButton.addEventListener('click', () => {
        content.classList.toggle('collapsed');
        toggleButton.textContent = content.classList.contains('collapsed') ? 'Expand' : 'Collapse';
    });
    
    header.appendChild(toggleButton);
    
    // Add to message element
    element.appendChild(header);
    element.appendChild(content);
    
    return element;
}

// Simple markdown to HTML conversion (for code blocks and basic formatting)
function markdownToHtml(markdown) {
    if (!markdown) return '';

    // Replace fenced code blocks with placeholders so later transforms don't
    // touch their content. The code content is HTML-escaped to prevent XSS.
    var preBlocks = [];
    var html = markdown.replace(/```(\w*)([\s\S]*?)```/g, function(match, language, code) {
        var safeLang = escapeHtml(language);
        var block = '<pre><code class="language-' + safeLang + '">' + escapeHtml(code.trim()) + '</code></pre>';
        preBlocks.push(block);
        return '\x00pre' + (preBlocks.length - 1) + '\x00';
    });

    // Convert inline code — escape the content to prevent HTML injection
    html = html.replace(/`([^`]+)`/g, function(match, code) {
        return '<code>' + escapeHtml(code) + '</code>';
    });

    // Convert line breaks only in non-code text
    html = html.replace(/\n/g, '<br>');

    // Restore pre blocks (newlines inside code are already preserved in the
    // escaped string; browser renders them correctly inside <pre>)
    html = html.replace(/\x00pre(\d+)\x00/g, function(match, idx) {
        return preBlocks[parseInt(idx, 10)];
    });

    return html;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function handleSearch() {
    currentSearch = searchInput.value.trim().toLowerCase();
    renderConversationList();
}

function handleDateFilter() {
    currentFilter = dateFilter.value;
    renderConversationList();
}

function refreshData() {
    // Show a confirmation dialog
    if (confirm('This will extract fresh data from OpenCode. Continue?')) {
        // Execute the Python script to refresh data
        fetch('/refresh-data', { method: 'POST' })
            .then(response => {
                if (!response.ok) throw new Error('Failed to refresh data');
                return response.json();
            })
            .then(data => {
                if (data.success) {
                    alert('Data refreshed successfully!');
                    loadConversationData(); // Reload the data
                } else {
                    alert(`Failed to refresh data: ${data.error}`);
                }
            })
            .catch(error => {
                alert(`Error: ${error.message}`);
            });
    }
}

function showLoadingState() {
    conversationList.innerHTML = '<div class="loading">Loading conversations...</div>';
    conversationView.innerHTML = '<div class="initial-message"><h2>Loading...</h2></div>';
}

function showErrorState(error) {
    conversationList.innerHTML = '<div class="error">Error loading conversations</div>';

    const errDiv = document.createElement('div');
    errDiv.className = 'error-message';

    const errTitle = document.createElement('h2');
    errTitle.textContent = 'Error Loading Data';

    const errMsg = document.createElement('p');
    errMsg.textContent = error.message;

    const errHint = document.createElement('p');
    errHint.textContent = 'Try running the extraction script first.';

    errDiv.appendChild(errTitle);
    errDiv.appendChild(errMsg);
    errDiv.appendChild(errHint);

    conversationView.innerHTML = '';
    conversationView.appendChild(errDiv);
}
