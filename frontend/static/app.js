(() => {
  'use strict';

  let token = localStorage.getItem('sentiport_token');
  let isSignUp = false;
  let isRecording = false;
  let recognition = null;

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => document.querySelectorAll(sel);

  const authScreen = $('#authScreen');
  const mainApp = $('#mainApp');
  const logoutBtn = $('#logoutBtn');
  const authForm = $('#authForm');
  const authSubmitBtn = $('#authSubmitBtn');
  const switchMode = $('#switchMode');
  const authStatus = $('#authStatus');
  const nameGroup = $('#nameGroup');

  // Navigation
  $$('.nav-item').forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      $$('.nav-item').forEach(l => l.classList.remove('active'));
      link.classList.add('active');
      $$('.screen').forEach(s => s.classList.add('hidden'));
      const section = link.dataset.section + 'Section';
      const el = document.getElementById(section);
      if (el) el.classList.remove('hidden');
    });
  });

  // Auth mode toggle
  switchMode.addEventListener('click', () => {
    isSignUp = !isSignUp;
    authSubmitBtn.textContent = isSignUp ? 'Create Account' : 'Sign In';
    switchMode.textContent = isSignUp ? 'Already have an account? Sign in' : "Don't have an account? Sign up";
    nameGroup.style.display = isSignUp ? 'block' : 'none';
    hideStatus();
  });

  function showStatus(msg, type) {
    authStatus.textContent = msg;
    authStatus.className = 'status-msg ' + type;
    authStatus.classList.remove('hidden');
  }

  function hideStatus() {
    authStatus.classList.add('hidden');
  }

  // Auth form submit
  authForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = $('#email').value.trim();
    const password = $('#password').value;
    const fullName = $('#fullName').value.trim();

    authSubmitBtn.disabled = true;
    authSubmitBtn.innerHTML = '<span class="spinner"></span>';

    try {
      const endpoint = isSignUp ? '/auth/signup' : '/auth/login';
      const body = { email, password };
      if (isSignUp && fullName) body.full_name = fullName;

      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });

      const data = await res.json();

      if (!res.ok) {
        showStatus(data.detail || 'Authentication failed', 'error');
        return;
      }

      token = data.access_token;
      localStorage.setItem('sentiport_token', token);
      showMain();
    } catch (err) {
      showStatus('Network error. Please try again.', 'error');
    } finally {
      authSubmitBtn.disabled = false;
      authSubmitBtn.textContent = isSignUp ? 'Create Account' : 'Sign In';
    }
  });

  // Logout
  logoutBtn.addEventListener('click', () => {
    localStorage.removeItem('sentiport_token');
    token = null;
    mainApp.classList.add('hidden');
    logoutBtn.classList.add('hidden');
    authScreen.classList.remove('hidden');
    hideStatus();
  });

  function showMain() {
    authScreen.classList.add('hidden');
    mainApp.classList.remove('hidden');
    logoutBtn.classList.remove('hidden');
    loadDashboard();
  }

  function authHeaders() {
    return { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };
  }

  // Dashboard
  async function loadDashboard() {
    if (!token) return;

    try {
      const [summaryRes, feedbackRes, anomaliesRes] = await Promise.all([
        fetch('/analytics/summary', { headers: authHeaders() }),
        fetch('/feedback', { headers: authHeaders() }),
        fetch('/analytics/anomalies', { headers: authHeaders() }),
      ]);

      if (summaryRes.ok) {
        const data = await summaryRes.json();
        $('#totalComplaints').textContent = data.total_complaints || 0;
        $('#closedComplaints').textContent = data.closed_complaints || 0;
        $('#openComplaints').textContent = data.unresolved_complaints || 0;
      }

      if (feedbackRes.ok) {
        const items = await feedbackRes.json();
        renderFeedbackList($('#complaintList'), items.slice(0, 5));
        renderFeedbackList($('#fullHistoryList'), items);
        $('#historyEmpty').classList.toggle('hidden', items.length > 0);
      }

      if (anomaliesRes.ok) {
        const data = await anomaliesRes.json();
        renderAnomalyList($('#anomalyList'), data.anomalies || []);
        renderAnomalyList($('#anomalyFullList'), data.anomalies || []);
        $('#anomalyEmpty').classList.toggle('hidden', (data.anomalies || []).length > 0);
      }
    } catch (err) {
      console.error('Dashboard load error:', err);
    }
  }

  function renderFeedbackList(container, items) {
    if (!container) return;
    if (!items.length) {
      container.innerHTML = '';
      return;
    }
    container.innerHTML = items.map(item => {
      const badgeClass = item.status === 'closed' ? 'badge-closed' : item.status === 'new' ? 'badge-new' : 'badge-open';
      const statusLabel = item.status === 'closed' ? 'Resolved' : item.status === 'new' ? 'New' : 'In Progress';
      return `<div class="item-card">
        <div class="item-title">${escapeHtml(item.customer_name)} <span class="badge ${badgeClass}">${statusLabel}</span></div>
        <div class="item-meta">${escapeHtml(item.analysis.complaint_type)} &middot; Urgency: ${(item.analysis.urgency_score * 100).toFixed(0)}%</div>
        <div class="item-text">${escapeHtml(truncate(item.complaint_text, 120))}</div>
      </div>`;
    }).join('');
  }

  function renderAnomalyList(container, anomalies) {
    if (!container) return;
    if (!anomalies.length) {
      container.innerHTML = '';
      return;
    }
    container.innerHTML = anomalies.map(driverId => `
      <div class="item-card">
        <div class="item-title">Driver: ${escapeHtml(driverId)}</div>
        <div class="item-meta">Flagged for unusual feedback volume</div>
      </div>
    `).join('');
  }

  // Feedback form
  $('#complaintForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = $('#submitFeedbackBtn');
    const customerName = $('#customerName').value.trim();
    const driverId = $('#driverId').value.trim();
    const complaintText = $('#complaintText').value.trim();

    if (!customerName || !complaintText) return;

    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Processing...';

    try {
      const body = { customer_name: customerName, complaint_text: complaintText };
      if (driverId) body.driver_id = driverId;

      const res = await fetch('/feedback', {
        method: 'POST',
        headers: authHeaders(),
        body: JSON.stringify(body),
      });

      if (!res.ok) {
        const err = await res.json();
        alert(err.detail || 'Failed to submit feedback');
        return;
      }

      const result = await res.json();
      showResponsePanel(result);
      $('#complaintForm').reset();
      loadDashboard();
    } catch (err) {
      alert('Network error submitting feedback.');
    } finally {
      btn.disabled = false;
      btn.textContent = 'Submit Feedback';
    }
  });

  function showResponsePanel(result) {
    const panel = $('#responsePanel');
    panel.classList.remove('hidden');

    const chips = $('#analysisChips');
    chips.innerHTML = `
      <span class="chip">Type: ${escapeHtml(result.analysis.complaint_type)}</span>
      <span class="chip">Sentiment: ${escapeHtml(result.analysis.sentiment)}</span>
      <span class="chip">Urgency: ${(result.analysis.urgency_score * 100).toFixed(0)}%</span>
    `;

    const draft = $('#draftResponseText');
    draft.textContent = result.draft_response;
  }

  // Voice Input (Web Speech API)
  const voiceInputBtn = $('#voiceInputBtn');
  const voiceStatus = $('#voiceStatus');

  if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onresult = (event) => {
      let finalTranscript = '';
      for (let i = event.resultIndex; i < event.results.length; i++) {
        if (event.results[i].isFinal) {
          finalTranscript += event.results[i][0].transcript;
        }
      }
      if (!finalTranscript) return;

      const textarea = $('#complaintText');
      const beforeVoice = textarea.dataset.beforeVoice || textarea.value || '';
      textarea.value = `${beforeVoice}${beforeVoice ? ' ' : ''}${finalTranscript.trim()}`;
    };

    recognition.onend = () => {
      if (isRecording) {
        stopRecording();
      }
    };

    recognition.onerror = () => {
      stopRecording();
    };

    voiceInputBtn.addEventListener('click', () => {
      const textarea = $('#complaintText');
      if (isRecording) {
        recognition.stop();
        return;
      }

      textarea.dataset.beforeVoice = textarea.value || '';
      recognition.start();
      startRecording();
    });
  } else {
    voiceInputBtn.style.display = 'none';
  }

  function startRecording() {
    isRecording = true;
    voiceInputBtn.classList.add('recording');
    voiceStatus.classList.remove('hidden');
    voiceStatus.textContent = 'Listening... Click mic to stop.';
  }

  function stopRecording() {
    isRecording = false;
    voiceInputBtn.classList.remove('recording');
    voiceStatus.classList.add('hidden');
    const textarea = $('#complaintText');
    delete textarea.dataset.beforeVoice;
  }

  // Voice Output (Text-to-Speech)
  $('#playResponseBtn').addEventListener('click', () => {
    const text = $('#draftResponseText').textContent?.trim();
    if (!text) {
      alert('No draft response available to play. Submit feedback first.');
      return;
    }

    if (!('speechSynthesis' in window)) {
      alert('Text-to-speech is not supported in this browser.');
      return;
    }

    try {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 0.95;
      utterance.pitch = 1;
      utterance.onstart = () => {
        voiceStatus.classList.remove('hidden');
        voiceStatus.textContent = 'Playing response...';
      };
      utterance.onend = () => {
        voiceStatus.classList.add('hidden');
      };
      utterance.onerror = (event) => {
        voiceStatus.classList.add('hidden');
        console.error('Speech synthesis error:', event.error);
        alert('Audio playback failed. Please try again in a compatible browser.');
      };
      window.speechSynthesis.speak(utterance);
    } catch (err) {
      console.error('Speech synthesis exception:', err);
      alert('Audio playback failed. Please try again.');
    }
  });

  // Utilities
  function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str || '';
    return div.innerHTML;
  }

  function truncate(str, len) {
    if (!str) return '';
    return str.length > len ? str.slice(0, len) + '...' : str;
  }

  // Init
  if (token) {
    showMain();
  } else {
    authScreen.classList.remove('hidden');
  }
})();
