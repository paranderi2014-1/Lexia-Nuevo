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
          <Link to="/nucleo" className="btn btn-lg" style={{ border: '1px solid rgba(255,255,255,0.32)', color: '#f8fafc' }}>
            Núcleo multiagente
          </Link>
        </div>
      </section>

      <section className="card card-pad">
        <span className="eyebrow">Núcleo de inteligencia jurídica</span>
        <h2 className="card-title">Agentes que recuperan fuentes, verifican y dejan trazabilidad</h2>
        <p className="small muted" style={{ marginTop: 6 }}>
          Cada consulta pasa por un orquestador que clasifica la materia, recupera normativa y
          jurisprudencia del corpus paraguayo, verifica cada cita contra la fuente y registra el flujo
          completo. Ningún escrito se presenta sin aprobación de un abogado.
        </p>
        <div className="grid grid-3" style={{ marginTop: '0.9rem' }}>
          <Link to="/ChatLeyPy" className="item-card">
            <strong>Investigación asistida</strong>
            <span className="small muted" style={{ display: 'block', marginTop: 4 }}>
              Respuesta con pasajes, fuentes oficiales y nivel de confianza.
            </span>
          </Link>
          <Link to="/expedientes" className="item-card">
            <strong>Análisis documental</strong>
            <span className="small muted" style={{ display: 'block', marginTop: 4 }}>
              PDF, DOCX y TXT con cronología, montos y consultas por página.
            </span>
          </Link>
          <Link to="/redactor" className="item-card">
            <strong>Borradores revisables</strong>
            <span className="small muted" style={{ display: 'block', marginTop: 4 }}>
              Plantillas aprobadas, campos pendientes visibles y aprobación humana.
            </span>
          </Link>
        </div>
      </section>
    </div>
  );
}
