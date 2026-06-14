document.addEventListener('DOMContentLoaded', () => {
    const applyForm = document.getElementById('apply-form');
    const startBtn = document.getElementById('start-btn');
    const terminalOutput = document.getElementById('terminal-output');
    
    if (applyForm) {
        applyForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            // UI State
            startBtn.disabled = true;
            startBtn.innerText = "Applying...";
            terminalOutput.innerHTML = '<p class="sys-msg">Initializing Agent...</p>';
            
            const formData = new FormData(applyForm);
            
            try {
                // Post form data (including resume file)
                const res = await fetch('/apply', {
                    method: 'POST',
                    body: formData
                });
                
                if (!res.ok) {
                    const data = await res.json();
                    throw new Error(data.error || "Failed to start agent.");
                }
                
                // Start SSE Stream
                startStreaming();
                
            } catch (err) {
                appendLog(`Error: ${err.message}`, 'error');
                resetBtn();
            }
        });
    }
    
    function startStreaming() {
        const eventSource = new EventSource('/stream');
        
        eventSource.onmessage = function(event) {
            if (event.data === "[DONE]") {
                eventSource.close();
                resetBtn();
                appendLog("Agent finished execution.", "sys-msg");
                return;
            }
            appendLog(event.data);
        };
        
        eventSource.onerror = function(event) {
            eventSource.close();
            resetBtn();
            appendLog("Stream disconnected.", "sys-msg");
        };
    }
    
    function appendLog(text, className = '') {
        const p = document.createElement('p');
        p.innerText = text;
        if (className) {
            p.className = className;
        }
        terminalOutput.appendChild(p);
        terminalOutput.scrollTop = terminalOutput.scrollHeight;
    }
    
    function resetBtn() {
        startBtn.disabled = false;
        startBtn.innerText = "Start Applying";
    }
});
