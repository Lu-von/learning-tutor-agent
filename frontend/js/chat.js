/* Chat service module with SSE streaming */

const ChatService = {
    API_BASE: 'http://localhost:8000',

    async sendMessage(message, sessionId, onChunk, onDone, onError) {
        try {
            const response = await fetch(`${this.API_BASE}/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message, session_id: sessionId }),
            });

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let buffer = '';

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });

                // Process SSE events
                const lines = buffer.split('\n');
                buffer = lines.pop() || '';

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        try {
                            const data = JSON.parse(line.slice(6));
                            if (line.includes('event: error') || data.error) {
                                onError && onError(data.error || 'Unknown error');
                                return;
                            }
                            if (data.reply) {
                                onChunk && onChunk(data);
                            }
                            if (line.includes('event: done')) {
                                onDone && onDone(data);
                            }
                        } catch (e) {
                            // Skip non-JSON lines
                        }
                    }
                }
            }
        } catch (e) {
            onError && onError(e.message);
        }
    },

    async generatePlan(subject, goal, weeks) {
        const resp = await fetch(`${this.API_BASE}/plan`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ subject, goal, duration_weeks: weeks }),
        });
        if (!resp.ok) throw new Error(await resp.text());
        return resp.json();
    },

    async analyzeCode(code, language, task, question) {
        const resp = await fetch(`${this.API_BASE}/code`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ code, language, task, question }),
        });
        if (!resp.ok) throw new Error(await resp.text());
        return resp.json();
    },

    async uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);
        const resp = await fetch(`${this.API_BASE}/upload`, {
            method: 'POST',
            body: formData,
        });
        if (!resp.ok) throw new Error(await resp.text());
        return resp.json();
    },

    async healthCheck() {
        try {
            const resp = await fetch(`${this.API_BASE}/health`);
            return resp.ok;
        } catch {
            return false;
        }
    }
};
