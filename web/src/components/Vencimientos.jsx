import { Link } from 'react-router-dom';
import { EXPEDIENTES } from '@/lib/data.js';

function diasHasta(iso) {
  const [y, m, d] = iso.split('-').map(Number);
  const hoy = new Date();
  const base = Date.UTC(hoy.getFullYear(), hoy.getMonth(), hoy.getDate());
  return Math.round((Date.UTC(y, m - 1, d) - base) / 86400000);
}

export default function Vencimientos() {
  const lista = EXPEDIENTES.filter((e) => e.proximo_vencimiento).sort((a, b) =>
    a.proximo_vencimiento.localeCompare(b.proximo_vencimiento)
  );

  return (
    <section className="card card-pad">
      <div className="row-between" style={{ marginBottom: '0.6rem' }}>
        <span className="eyebrow">Semáforo procesal</span>
        <Link to="/visor-expedientes" className="small link">Ver expedientes</Link>
      </div>
      <h2 className="card-title">Próximos vencimientos de tus expedientes</h2>
      <div className="venc-list">
        {lista.map((exp) => {
          const dias = diasHasta(exp.proximo_vencimiento);
          const punto = dias <= 7 ? 'dot-rojo' : dias <= 21 ? 'dot-ambar' : 'dot-verde';
          const texto = dias < 0 ? `Vencido hace ${Math.abs(dias)} d` : dias === 0 ? 'Vence hoy' : `Vence en ${dias} días`;
          return (
            <Link key={exp.id} to={`/visor-expedientes/${exp.id}`} className="venc-row">
              <span className={`dot ${punto}`} />
              <span className="venc-main">
                <strong>{exp.caratula}</strong>
                <span className="small muted">{exp.numero} · {exp.fuero}</span>
              </span>
              <span className="venc-dias">{texto}</span>
            </Link>
          );
        })}
      </div>
    </section>
  );
}
