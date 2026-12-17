import { ENLACES } from '@/lib/contenido.js';

export default function Enlaces() {
  return (
    <div className="stack">
      <section className="card card-pad">
        <span className="eyebrow">Fuentes oficiales</span>
        <h1 className="card-title">Enlaces de interés</h1>
        <p className="small muted">
          Portales oficiales para verificar normativa, jurisprudencia y datos registrales. El núcleo
          multiagente sólo considera oficiales los dominios terminados en gov.py.
        </p>
      </section>

      {ENLACES.map((grupo) => (
        <section key={grupo.grupo} className="card card-pad">
          <span className="eyebrow">{grupo.grupo}</span>
          <div className="grid grid-3" style={{ marginTop: '0.6rem' }}>
            {grupo.items.map((item) => (
              <a key={item.url} href={item.url} target="_blank" rel="noreferrer" className="item-card">
                <strong>{item.nombre}</strong>
                <span className="small muted" style={{ display: 'block', marginTop: 4 }}>{item.detalle}</span>
                <span className="small mono" style={{ display: 'block', marginTop: 6 }}>{item.url}</span>
              </a>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
