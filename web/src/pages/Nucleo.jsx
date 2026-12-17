import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '@/lib/api.js';

const ESTADOS = [
  { id: 'todos', label: 'Todos' },
  { id: 'implementado', label: 'Implementados' },
  { id: 'parcial', label: 'Parciales' },
  { id: 'planificado', label: 'Planificados' },
];

const COLOR = {
  implementado: 'hsl(var(--exito))',
  parcial: 'hsl(var(--oro))',
  planificado: 'hsl(var(--muted-foreground))',
};

export default function Nucleo() {
  const [agentes, setAgentes] = useState([]);
  const [resumen, setResumen] = useState(null);
  const [metricas, setMetricas] = useState(null);
  const [consultas, setConsultas] = useState([]);
  const [filtro, setFiltro] = useState('todos');
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    Promise.all([api('/api/agentes'), api('/api/metricas'), api('/api/consultas')])
      .then(([a, m, c]) => {
        setAgentes(a.agentes);
        setResumen(a.resumen);
        setMetricas(m);
        setConsultas(c.consultas);
      })
      .catch((err) => setError(err.message))
      .finally(() => setCargando(false));
  }, []);

  const visibles = useMemo(
    () => (filtro === 'todos' ? agentes : agentes.filter((a) => a.estado === filtro)),
    [agentes, filtro]
  );

  return (
    <div className="stack">
      <section className="card card-pad">
        <div className="row-between">
          <span className="eyebrow">Matriz de trazabilidad</span>
          {metricas && <span className="pill">{metricas.generacion === 'gemini' ? 'Motor generativo activo' : 'Modo recuperación documental'}</span>}
        </div>
        <h1 className="card-title">Núcleo multiagente jurídico</h1>
        <p className="small muted">
          Los 54 agentes del informe están mapeados a un componente real o a una etapa planificada con su
          justificación. Ningún agente se declara operativo sin componente y prueba asociados.
        </p>
        {error && <p className="small" style={{ color: 'hsl(var(--urgente))' }}>{error}</p>}
        {cargando && <p className="small muted">Cargando registro…</p>}

        {resumen && (
          <div className="grid grid-4" style={{ marginTop: '0.9rem' }}>
            <div className="card card-pad">
              <span className="eyebrow">Implementados</span>
              <div className="stat-num">{resumen.implementado}</div>
            </div>
            <div className="card card-pad">
              <span className="eyebrow">Parciales</span>
              <div className="stat-num">{resumen.parcial}</div>
            </div>
            <div className="card card-pad">
              <span className="eyebrow">Planificados</span>
              <div className="stat-num">{resumen.planificado}</div>
            </div>
            <div className="card card-pad">
              <span className="eyebrow">Corpus</span>
              <div className="stat-num">{metricas?.corpus?.fuentes ?? 0}</div>
              <span className="small muted">fuentes · {metricas?.corpus?.pasajes ?? 0} pasajes</span>
            </div>
          </div>
        )}
      </section>

      {metricas && (
        <section className="card card-pad">
          <span className="eyebrow">Actividad del núcleo</span>
          <div className="grid grid-4" style={{ marginTop: '0.6rem' }}>
            <div><span className="small muted">Consultas</span><div className="stat-num">{metricas.consultas}</div></div>
            <div><span className="small muted">Duración promedio</span><div className="stat-num">{metricas.duracion_promedio_ms} ms</div></div>
            <div><span className="small muted">Documentos</span><div className="stat-num">{metricas.documentos}</div></div>
            <div><span className="small muted">Eventos auditados</span><div className="stat-num">{metricas.eventos_auditoria}</div></div>
          </div>
          <p className="small muted" style={{ marginTop: '0.6rem' }}>
            Distribución de confianza: {Object.entries(metricas.niveles_confianza).map(([n, c]) => `${n} ${c}`).join(' · ') || 'sin consultas aún'}
          </p>
        </section>
      )}

      <section className="card card-pad">
        <div className="row-between">
          <span className="eyebrow">Agentes</span>
          <div className="tabs">
            {ESTADOS.map((estado) => (
              <button
                key={estado.id}
                type="button"
                className={`tab ${filtro === estado.id ? 'active' : ''}`}
                onClick={() => setFiltro(estado.id)}
                style={filtro === estado.id ? { borderColor: 'hsl(var(--accent))' } : undefined}
              >
                {estado.label}
              </button>
            ))}
          </div>
        </div>

        <div style={{ overflowX: 'auto', marginTop: '0.6rem' }}>
          <table className="table">
            <thead>
              <tr>
                <th>#</th><th>Agente</th><th>Catálogo</th><th>Prioridad</th><th>Módulo</th>
                <th>Estado</th><th>Componente</th><th>Prueba</th>
              </tr>
            </thead>
            <tbody>
              {visibles.map((agente) => (
                <tr key={agente.n}>
                  <td className="mono">{agente.n}</td>
                  <td>
                    <strong>{agente.nombre}</strong>
                    <div className="small muted" style={{ maxWidth: 360 }}>{agente.justificacion}</div>
                  </td>
                  <td className="mono">{agente.catalogo}</td>
                  <td>{agente.prioridad}</td>
                  <td className="small">{agente.modulo}</td>
                  <td>
                    <span className="small" style={{ color: COLOR[agente.estado], fontWeight: 700 }}>
                      {agente.estado}
                    </span>
                  </td>
                  <td className="small mono">{agente.componente || '—'}</td>
                  <td className="small mono">{agente.prueba || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="card card-pad">
        <div className="row-between">
          <span className="eyebrow">Últimas consultas</span>
          <Link to="/auditoria" className="small link">Ver auditoría</Link>
        </div>
        {consultas.length === 0 ? (
          <p className="small muted" style={{ marginTop: '0.5rem' }}>
            Todavía no hay consultas registradas. Abrí el Chat Ley Py para ejecutar el flujo completo.
          </p>
        ) : (
          <table className="table" style={{ marginTop: '0.5rem' }}>
            <thead>
              <tr><th>#</th><th>Consulta</th><th>Materia</th><th>Confianza</th><th>Usuario</th><th>Duración</th></tr>
            </thead>
            <tbody>
              {consultas.map((c) => (
                <tr key={c.id}>
                  <td className="mono">{c.id}</td>
                  <td className="small">{c.consulta}</td>
                  <td className="small">{c.materia || '—'}</td>
                  <td className="small">{c.nivel_confianza || '—'}</td>
                  <td className="small">{c.usuario}</td>
                  <td className="small mono">{c.duration_ms} ms</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  );
}
