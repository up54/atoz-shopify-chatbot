const API = localStorage.getItem('atoz_api') || 'http://localhost:8000/v1/chat';

const chat = document.getElementById('chat');
const input = document.getElementById('msg');
const send = document.getElementById('send');

function bubble(role, text, citations=[]) {
  const div = document.createElement('div');
  div.className = `msg ${role}`;
  div.innerText = text;
  if (citations && citations.length) {
    const c = document.createElement('div');
    c.className = 'cite';
    c.innerText = 'Sources: ' + citations.map(x => x.source).filter(Boolean).join(', ');
    div.appendChild(document.createElement('br'));
    div.appendChild(c);
  }
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}

async function ask() {
  const text = input.value.trim();
  if (!text) return;
  bubble('user', text);
  input.value='';
  const payload = {
    user_id: 'guest',
    messages: [{role:'user', content: text}],
    metadata: { client: 'web' }
  };
  try {
    const res = await fetch(API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    bubble('bot', data.reply, data.citations || []);
  } catch (e) {
    bubble('bot', 'Sorry, I could not reach the server. Is it running on port 8000?');
  }
}

send.addEventListener('click', ask);
input.addEventListener('keydown', (e)=>{ if(e.key==='Enter') ask(); });

// Greet
bubble('bot', 'Hi! I\'m the AtoZ Shopify assistant. Ask me about orders, returns, refunds, warranty, or products.');
