import { useEffect, useState } from 'react';
import { api } from '@/lib/api.js';

export default function Auditoria() {
  const [eventos, setEventos] = useState([]);
  const [metricas, setMetricas] = useState(null);
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    Promise.all([api('/api/auditoria'), api('/api/metricas')])
      .then(([a, m]) => {
        setEventos(a.eventos);
        setMetricas(m);
      })
      .catch((err) => setError(err.message))
      .finally(() => setCargando(false));
  }, []);

  return (
    <div className="stack">
      <section className="card card-pad">
        <span className="eyebrow">Trazabilidad</span>
        <h1 className="card-title">Auditoría de operaciones</h1>
        <p className="small muted">
          Cada consulta, acceso a documento, cálculo y aprobación queda registrado con usuario, entidad y
          detalle. La bitácora es por organización.
        </p>
        {error && <p className="small" style={{ color: 'hsl(var(--urgente))' }}>{error}</p>}
        {cargando && <p className="small muted">Cargando bitácora…</p>}
        {metricas && (
          <div className="grid grid-4" style={{ marginTop: '0.7rem' }}>
            <div><span className="small muted">Consultas</span><div className="stat-num">{metricas.consultas}</div></div>
            <div><span className="small muted">Documentos</span><div className="stat-num">{metricas.documentos}</div></div>
            <div><span className="small muted">Borradores</span><div className="stat-num">{Object.values(metricas.borradores).reduce((a, b) => a + b, 0)}</div></div>
            <div><span className="small muted">Eventos</span><div className="stat-num">{metricas.eventos_auditoria}</div></div>
          </div>
        )}
      </section>

      <section className="card card-pad">
        <span className="eyebrow">Últimos eventos</span>
        {eventos.length === 0 ? (
          <p className="small muted" style={{ marginTop: '0.5rem' }}>Sin eventos registrados.</p>
        ) : (
          <table className="table" style={{ marginTop: '0.5rem' }}>
            <thead>
              <tr><th>Fecha</th><th>Usuario</th><th>Acción</th><th>Entidad</th><th>Detalle</th></tr>
            </thead>
            <tbody>
              {eventos.map((evento) => (
                <tr key={evento.id}>
                  <td className="mono small">{evento.created_at}</td>
                  <td className="small">{evento.usuario || '—'}</td>
                  <td className="small">{evento.accion}</td>
                  <td className="small mono">{evento.entidad ? `${evento.entidad}#${evento.entidad_id ?? '—'}` : '—'}</td>
                  <td className="small muted">{JSON.stringify(evento.detalle)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  );
}
