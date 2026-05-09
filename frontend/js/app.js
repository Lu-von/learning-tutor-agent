/* Main application controller */

(function() {
    'use strict';

    // ── State ──────────────────────────────────────────────────────
    let sessionId = null;
    let currentPanel = 'chat';

    // ── DOM References ──────────────────────────────────────────────
    const $ = (sel) => document.querySelector(sel);
    const $$ = (sel) => document.querySelectorAll(sel);

    const chatMessages = $('#chatMessages');
    const chatInput = $('#chatInput');
    const sendBtn = $('#sendBtn');
    const newChatBtn = $('#newChatBtn');
    const sessionIdEl = $('#sessionId');

    const planSubject = $('#planSubject');
    const planGoal = $('#planGoal');
    const planWeeks = $('#planWeeks');
    const genPlanBtn = $('#genPlanBtn');
    const planResult = $('#planResult');

    const codeInput = $('#codeInput');
    const codeLanguage = $('#codeLanguage');
    const codeTask = $('#codeTask');
    const codeQuestion = $('#codeQuestion');
    const analyzeCodeBtn = $('#analyzeCodeBtn');
    const codeResult = $('#codeResult');

    const uploadArea = $('#uploadArea');
    const uploadBtn = $('#uploadBtn');
    const fileInput = $('#fileInput');
    const uploadStatus = $('#uploadStatus');
    const knowledgeInput = $('#knowledgeInput');
    const knowledgeSendBtn = $('#knowledgeSendBtn');
    const knowledgeMessages = $('#knowledgeMessages');

    // ── Navigation ─────────────────────────────────────────────────
    $$('.nav-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            currentPanel = btn.dataset.panel;
            $$('.nav-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            $$('.panel').forEach(p => p.classList.remove('active'));
            $(`#panel-${currentPanel}`).classList.add('active');
        });
    });

    // ── Chat Panel ─────────────────────────────────────────────────
    function addMessage(container, role, content, agentType) {
        const div = document.createElement('div');
        div.className = `message ${role}`;

        const label = agentType ? `<div class="msg-label">${agentLabel(agentType)}</div>` : '';

        div.innerHTML = `
            ${label}
            <div class="msg-content">${MarkdownRenderer.render(content)}</div>
        `;
        container.appendChild(div);
        container.scrollTop = container.scrollHeight;
        return div;
    }

    function agentLabel(type) {
        const labels = {
            tutor: '学科辅导Agent',
            code: '代码助手Agent',
            planner: '学习规划Agent',
            knowledge: '知识检索Agent',
        };
        return labels[type] || type || '';
    }

    function addTypingIndicator(container) {
        const div = document.createElement('div');
        div.className = 'message assistant';
        div.innerHTML = '<div class="msg-content"><div class="typing-indicator"><span></span><span></span><span></span></div></div>';
        container.appendChild(div);
        container.scrollTop = container.scrollHeight;
        return div;
    }

    // Clear welcome message on first interaction
    function clearWelcomeIfPresent(container) {
        const welcome = container.querySelector('.welcome-message');
        if (welcome) welcome.remove();
    }

    async function sendChatMessage() {
        const text = chatInput.value.trim();
        if (!text) return;

        clearWelcomeIfPresent(chatMessages);
        addMessage(chatMessages, 'user', text);
        chatInput.value = '';
        chatInput.style.height = 'auto';

        sendBtn.disabled = true;
        const typing = addTypingIndicator(chatMessages);
        let replyContent = '';
        let replyAgent = '';

        await ChatService.sendMessage(
            text, sessionId,
            (data) => {
                // onChunk
                if (typing) typing.remove();
                if (!replyContent) {
                    // First chunk - create the message element
                    replyContent = data.reply;
                    replyAgent = data.agent_type;
                    addMessage(chatMessages, 'assistant', replyContent, replyAgent);
                } else {
                    // Update existing (for true streaming, but SSE returns full reply)
                    replyContent = data.reply;
                }
                sessionId = data.session_id;
                updateSessionDisplay();
            },
            (data) => {
                // onDone
                sessionId = data.session_id;
                updateSessionDisplay();
            },
            (error) => {
                // onError
                if (typing) typing.remove();
                addMessage(chatMessages, 'assistant', `错误: ${error}`);
            }
        );

        sendBtn.disabled = false;
        chatInput.focus();
    }

    sendBtn.addEventListener('click', sendChatMessage);
    chatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendChatMessage();
        }
    });
    chatInput.addEventListener('input', () => {
        chatInput.style.height = 'auto';
        chatInput.style.height = chatInput.scrollHeight + 'px';
    });

    // Hint chips
    $$('.hint-chip').forEach(chip => {
        chip.addEventListener('click', () => {
            chatInput.value = chip.dataset.text;
            sendChatMessage();
        });
    });

    newChatBtn.addEventListener('click', () => {
        sessionId = null;
        chatMessages.innerHTML = `
            <div class="welcome-message">
                <h2>&#x1F393; 欢迎使用智能学习辅导系统</h2>
                <p>我可以帮助您：</p>
                <ul>
                    <li><strong>学科辅导</strong> — 数学、计算机、物理等学科概念解释</li>
                    <li><strong>代码分析</strong> — 代码解释、调试、优化建议</li>
                    <li><strong>学习计划</strong> — 制定个性化学习路线</li>
                    <li><strong>知识检索</strong> — 基于上传资料回答问题</li>
                </ul>
                <p class="hint">请在下方输入您的问题开始对话</p>
            </div>
        `;
        updateSessionDisplay();
    });

    function updateSessionDisplay() {
        sessionIdEl.textContent = sessionId ? `Session: ${sessionId.slice(0, 8)}...` : '未连接';
    }

    // ── Plan Panel ─────────────────────────────────────────────────
    genPlanBtn.addEventListener('click', async () => {
        const subject = planSubject.value.trim();
        const goal = planGoal.value.trim();
        const weeks = parseInt(planWeeks.value) || 4;

        if (!subject || !goal) {
            alert('请填写学科名称和学习目标');
            return;
        }

        genPlanBtn.disabled = true;
        genPlanBtn.textContent = '生成中...';
        planResult.innerHTML = '<div class="empty-state"><p>正在生成学习计划...</p></div>';

        try {
            const data = await ChatService.generatePlan(subject, goal, weeks);
            planResult.innerHTML = `<div class="msg-content">${MarkdownRenderer.render(data.plan)}</div>`;
        } catch (e) {
            planResult.innerHTML = `<div class="empty-state"><p>生成失败: ${e.message}</p></div>`;
        } finally {
            genPlanBtn.disabled = false;
            genPlanBtn.textContent = '生成计划';
        }
    });

    // ── Code Panel ─────────────────────────────────────────────────
    analyzeCodeBtn.addEventListener('click', async () => {
        const code = codeInput.value.trim();
        const language = codeLanguage.value;
        const task = codeTask.value;
        const question = codeQuestion.value.trim();

        if (!code) {
            alert('请粘贴代码或描述需求');
            return;
        }

        analyzeCodeBtn.disabled = true;
        analyzeCodeBtn.textContent = '分析中...';
        codeResult.innerHTML = '<div class="empty-state"><p>正在分析代码...</p></div>';

        try {
            const data = await ChatService.analyzeCode(code, language, task, question);
            codeResult.innerHTML = `<div class="msg-content">${MarkdownRenderer.render(data.result)}</div>`;
        } catch (e) {
            codeResult.innerHTML = `<div class="empty-state"><p>分析失败: ${e.message}</p></div>`;
        } finally {
            analyzeCodeBtn.disabled = false;
            analyzeCodeBtn.textContent = '分析代码';
        }
    });

    // ── Knowledge Panel ─────────────────────────────────────────────
    uploadBtn.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length) uploadFile(fileInput.files[0]);
    });

    uploadArea.addEventListener('click', () => fileInput.click());
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });
    uploadArea.addEventListener('dragleave', () => uploadArea.classList.remove('drag-over'));
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        const file = e.dataTransfer.files[0];
        if (file) uploadFile(file);
    });

    async function uploadFile(file) {
        uploadStatus.innerHTML = `<p>正在上传 ${file.name}...</p>`;
        try {
            const data = await ChatService.uploadFile(file);
            uploadStatus.innerHTML = `
                <p style="color: var(--success)">&#x2713; ${data.message}</p>
            `;
        } catch (e) {
            uploadStatus.innerHTML = `<p style="color: var(--error)">上传失败: ${e.message}</p>`;
        }
    }

    async function sendKnowledgeQuery() {
        const text = knowledgeInput.value.trim();
        if (!text) return;

        clearWelcomeIfPresent(knowledgeMessages);
        addMessage(knowledgeMessages, 'user', text);
        knowledgeInput.value = '';

        knowledgeSendBtn.disabled = true;
        const typing = addTypingIndicator(knowledgeMessages);

        await ChatService.sendMessage(
            text, null,
            (data) => {
                if (typing) typing.remove();
                addMessage(knowledgeMessages, 'assistant', data.reply, 'knowledge');
                sessionId = data.session_id;
                updateSessionDisplay();
            },
            (data) => {
                sessionId = data.session_id;
                updateSessionDisplay();
            },
            (error) => {
                if (typing) typing.remove();
                addMessage(knowledgeMessages, 'assistant', `错误: ${error}`);
            }
        );

        knowledgeSendBtn.disabled = false;
        knowledgeInput.focus();
    }

    knowledgeSendBtn.addEventListener('click', sendKnowledgeQuery);
    knowledgeInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            sendKnowledgeQuery();
        }
    });

    // ── Health Check ───────────────────────────────────────────────
    async function checkHealth() {
        const ok = await ChatService.healthCheck();
        if (!ok) {
            sessionIdEl.textContent = '服务未连接';
            sessionIdEl.style.color = 'var(--error)';
        }
    }

    // Periodically check backend health
    setInterval(checkHealth, 30000);
    checkHealth();
})();
