import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '@/lib/api.js';
import { useAuth } from '@/lib/auth.jsx';

function diasHasta(iso) {
  const [y, m, d] = iso.split('-').map(Number);
  const hoy = new Date();
  const base = Date.UTC(hoy.getFullYear(), hoy.getMonth(), hoy.getDate());
  return Math.round((Date.UTC(y, m - 1, d) - base) / 86400000);
}

export default function Vencimientos() {
  const { user } = useAuth();
  const [lista, setLista] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!user) {
      setCargando(false);
      return;
    }
    api('/api/expedientes')
      .then((data) => setLista((data.expedientes || []).filter((e) => e.proximo_vencimiento)))
      .catch((err) => setError(err.message))
      .finally(() => setCargando(false));
  }, [user]);

  return (
    <section className="card card-pad">
      <div className="row-between" style={{ marginBottom: '0.6rem' }}>
        <span className="eyebrow">Semáforo procesal</span>
        <Link to="/expedientes" className="small link">Ver expedientes</Link>
      </div>
      <h2 className="card-title">Próximos vencimientos de tus expedientes</h2>
      {cargando && <p className="small muted">Cargando expedientes…</p>}
      {error && <p className="small" style={{ color: 'hsl(var(--urgente))' }}>{error}</p>}
      {!cargando && !error && lista.length === 0 && (
        <p className="small muted" style={{ margin: 0 }}>
          No hay vencimientos cargados. Creá un expediente con fecha de vencimiento para ver el semáforo.
        </p>
      )}
      <div className="venc-list">
        {lista.map((exp) => {
          const dias = diasHasta(exp.proximo_vencimiento);
          const punto = dias <= 7 ? 'dot-rojo' : dias <= 21 ? 'dot-ambar' : 'dot-verde';
          const texto = dias < 0 ? `Vencido hace ${Math.abs(dias)} d` : dias === 0 ? 'Vence hoy' : `Vence en ${dias} días`;
          return (
            <Link key={exp.id} to="/expedientes" className="venc-row">
              <span className={`dot ${punto}`} />
              <span className="venc-main">
                <strong>{exp.caratula}</strong>
                <span className="small muted">{exp.numero || 'sin número'} · {exp.fuero}</span>
              </span>
              <span className="venc-dias">{texto}</span>
            </Link>
          );
        })}
      </div>
    </section>
  );
}
