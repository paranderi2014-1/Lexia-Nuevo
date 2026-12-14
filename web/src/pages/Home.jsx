import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <div style={{ display: 'grid', gap: '1.25rem' }}>
      <section className="hero">
        <span className="badge" style={{ borderColor: 'rgba(255,255,255,0.25)', color: 'rgba(248,250,252,0.8)' }}>
          Asunción, Paraguay · www.lexiapy.com
        </span>
        <h1>
          Tecnología justa
          <br />
          para el derecho paraguayo.
        </h1>
        <p style={{ marginTop: '0.9rem', maxWidth: 620, color: 'rgba(248,250,252,0.78)', fontSize: '0.95rem' }}>
          LEX IA PARAGUAY amplifica 12 facultades del profesional legal: chat con citas de artículos,
          visor y análisis de expedientes, redactor judicial y calculadora de plazos con feriados de la CSJ.
        </p>
        <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap', marginTop: '1.4rem' }}>
          <Link to="/ChatLeyPy" className="btn btn-lg" style={{ background: 'hsl(var(--oro))', color: '#0b1a29' }}>
            Abrir Chat Ley Py
          </Link>
          <Link to="/calculadora" className="btn btn-lg" style={{ border: '1px solid rgba(255,255,255,0.32)', color: '#f8fafc' }}>
            Calcular plazos
          </Link>
        </div>
      </section>
    </div>
  );
}
