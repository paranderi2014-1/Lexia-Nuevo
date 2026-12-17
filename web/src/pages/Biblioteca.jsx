import { Link } from 'react-router-dom';
import { BIBLIOTECA } from '@/lib/data.js';

export default function Biblioteca() {
  const grupos = BIBLIOTECA.reduce((acc, item) => {
    acc[item.categoria] = [...(acc[item.categoria] || []), item];
    return acc;
  }, {});

  return (
    <div className="stack">
      <section className="card card-pad">
        <span className="eyebrow">Biblioteca jurídica</span>
        <h1 className="card-title">Modelos, guías y referencias</h1>
        <p className="small muted">
          Los modelos abren el redactor con la plantilla correspondiente. Las guías remiten a las
          herramientas del núcleo.
        </p>
      </section>

      {Object.entries(grupos).map(([categoria, items]) => (
        <section key={categoria} className="card card-pad">
          <span className="eyebrow">{categoria}</span>
          <div className="grid grid-3" style={{ marginTop: '0.6rem' }}>
            {items.map((item) => (
              <Link key={item.id} to={item.destino || '/redactor'} className="item-card">
                <strong>{item.titulo}</strong>
                <span className="small muted" style={{ display: 'block', marginTop: 4 }}>
                  {item.detalle || item.descripcion}
                </span>
              </Link>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
