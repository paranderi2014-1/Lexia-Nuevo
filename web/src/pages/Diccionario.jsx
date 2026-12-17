import { DICCIONARIO } from '@/lib/contenido.js';

export default function Diccionario() {
  return (
    <div className="stack">
      <section className="card card-pad">
        <span className="eyebrow">Glosario jurídico paraguayo</span>
        <h1 className="card-title">Diccionario de términos</h1>
        <p className="small muted">
          Definiciones de referencia del producto. Cada término cita la norma base; verificá el texto
          vigente en el BACN antes de usarlo en un escrito.
        </p>
      </section>

      <section className="card card-pad">
        <div className="grid grid-2">
          {DICCIONARIO.map((item) => (
            <div key={item.termino} className="list-item">
              <div>
                <strong>{item.termino}</strong>
                <p className="small muted" style={{ margin: '0.2rem 0 0' }}>{item.definicion}</p>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
