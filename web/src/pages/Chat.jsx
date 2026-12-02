import { useState } from 'react';
import { Send } from 'lucide-react';
import { responderConsulta, SUGERENCIAS_CHAT } from '@/lib/chat.js';

const INICIAL = [
  {
    id: 'b0',
    role: 'bot',
    texto:
      'Hola, soy Ley Py. Puedo orientarte con artículos del derecho paraguayo: laboral, civil, niñez y plazos procesales. ¿Qué necesitás consultar?',
  },
];

export default function Chat() {
  const [mensajes, setMensajes] = useState(INICIAL);
  const [texto, setTexto] = useState('');
  const [pensando, setPensando] = useState(false);

  const enviar = (valor) => {
    const consulta = (valor ?? texto).trim();
    if (!consulta || pensando) return;
    setMensajes((lista) => [...lista, { id: `u-${Date.now()}`, role: 'user', texto: consulta }]);
    setTexto('');
    setPensando(true);
    setTimeout(() => {
      setMensajes((lista) => [...lista, { id: `b-${Date.now()}`, role: 'bot', texto: responderConsulta(consulta) }]);
      setPensando(false);
    }, 700);
  };

  return (
    <div className="chat-shell">
      <div className="card chat-card">
        <div className="chat-head">
          <span className="eyebrow">Asistente jurídico</span>
          <h1 className="card-title" style={{ fontSize: '1.1rem' }}>Chat Ley Py</h1>
          <p className="small muted" style={{ margin: '0.15rem 0 0' }}>Respuestas con citas de artículos y fuentes oficiales.</p>
        </div>
        <div className="chat-scroll">
          {mensajes.map((m) => (
            <div key={m.id} className={`msg-row ${m.role === 'user' ? 'user-row' : ''}`}>
              <div className={`msg ${m.role}`}>{m.texto}</div>
            </div>
          ))}
          {pensando && <p className="small muted">Ley Py está verificando en fuentes oficiales…</p>}
        </div>
        <div className="chat-sugerencias">
          {SUGERENCIAS_CHAT.map((s) => (
            <button key={s} type="button" className="suggestion" onClick={() => enviar(s)}>{s}</button>
          ))}
        </div>
        <form className="chat-form" onSubmit={(e) => { e.preventDefault(); enviar(); }}>
          <input value={texto} onChange={(e) => setTexto(e.target.value)} placeholder="Escribí tu consulta jurídica…" />
          <button className="btn btn-primary" type="submit" disabled={pensando} style={{ padding: '0 1rem' }}>
            <Send size={16} />
          </button>
        </form>
      </div>
    </div>
  );
}
