import { GUIA_CIUDADANA } from '@/lib/contenido.js';

export default function Ciudadano() {
  return (
    <div className="stack">
      <section className="card card-pad">
        <span className="eyebrow">Espacio ciudadano</span>
        <h1 className="card-title">Guías prácticas</h1>
        <p className="small muted">
          Orientación general sobre trámites frecuentes. No sustituye el asesoramiento de un abogado ni
          constituye un dictamen sobre un caso concreto.
        </p>
      </section>

      <section className="card card-pad">
        <div className="grid grid-2">
          {GUIA_CIUDADANA.map((guia) => (
            <div key={guia.id} className="list-item">
              <div>
                <strong>{guia.titulo}</strong>
                <p className="small muted" style={{ margin: '0.2rem 0 0.5rem' }}>{guia.detalle}</p>
                <ol className="small" style={{ margin: 0, paddingLeft: '1.1rem' }}>
                  {guia.pasos.map((paso) => <li key={paso}>{paso}</li>)}
                </ol>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
