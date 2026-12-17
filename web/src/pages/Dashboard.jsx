import { useState } from 'react';
import { Link } from 'react-router-dom';
import { ShieldCheck } from 'lucide-react';
import { FUEROS, TIPOS_CLIENTE } from '@/lib/data.js';
import { Reloj } from '@/components/Reloj.jsx';
import Vencimientos from '@/components/Vencimientos.jsx';
import Faqs from '@/components/Faqs.jsx';
import { useToast } from '@/components/Toast.jsx';

export default function Dashboard() {
  const [fuero, setFuero] = useState(FUEROS[0]);
  const [tipo, setTipo] = useState(TIPOS_CLIENTE[0]);
  const [texto, setTexto] = useState('');
  const [enviando, setEnviando] = useState(false);
  const toast = useToast();

  const enviar = (event) => {
    event.preventDefault();
    if (!texto.trim()) return;
    setEnviando(true);
    setTimeout(() => {
      setEnviando(false);
      setTexto('');
      toast('Consulta registrada con sello horario oficial.');
    }, 900);
  };

  return (
    <div className="stack">
      <section className="hero" style={{ padding: '1.6rem' }}>
        <span className="badge on-dark"><ShieldCheck size={12} /> Portal Seguro Judicial</span>
        <h1 className="hero-1">Estimado,</h1>
        <p style={{ color: 'rgba(248,250,252,0.72)', margin: '0 0 0.9rem', fontSize: '0.9rem' }}>
          Tu consulta ingresa a la cola de triage legal con sello horario oficial.
        </p>
        <div className="eyebrow" style={{ color: 'rgba(248,250,252,0.55)' }}>Hora oficial Paraguay</div>
        <Reloj />
        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginTop: '1rem' }}>
          <Link to="/ChatLeyPy" className="btn btn-sm" style={{ background: 'hsl(var(--oro))', color: '#0b1a29' }}>
            Abrir Chat Ley Py
          </Link>
          <Link to="/nucleo" className="btn btn-sm btn-outline" style={{ borderColor: 'rgba(255,255,255,0.32)', color: '#f8fafc' }}>
            Ver núcleo multiagente
          </Link>
        </div>
      </section>

      <form className="card card-pad" onSubmit={enviar}>
        <div className="row-between">
          <span className="eyebrow">Contacto tiempo real con reloj vivo</span>
          <span className="badge exito">15 min</span>
        </div>
        <p className="small muted" style={{ marginTop: 6 }}>
          Tu consulta ingresa a la cola de triage legal con sello horario oficial.
        </p>
        <div className="grid grid-2">
          <div>
            <label className="label" htmlFor="fuero">Área / Fuero</label>
            <select id="fuero" value={fuero} onChange={(e) => setFuero(e.target.value)}>
              {FUEROS.map((f) => <option key={f}>{f}</option>)}
            </select>
          </div>
          <div>
            <label className="label" htmlFor="tipo">Empresa / Particular</label>
            <select id="tipo" value={tipo} onChange={(e) => setTipo(e.target.value)}>
              {TIPOS_CLIENTE.map((t) => <option key={t}>{t}</option>)}
            </select>
          </div>
        </div>
        <textarea style={{ marginTop: '0.7rem' }} value={texto} onChange={(e) => setTexto(e.target.value)} placeholder="Contá brevemente tu consulta…" />
        <button className="btn btn-primary btn-lg" type="submit" disabled={enviando} style={{ width: '100%', marginTop: '0.7rem' }}>
          {enviando ? 'Registrando consulta…' : 'Agendar consulta · Respuesta en 15 min'}
        </button>
      </form>

      <Vencimientos />
      <Faqs />
    </div>
  );
}
