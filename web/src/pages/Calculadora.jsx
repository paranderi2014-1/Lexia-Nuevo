import { useEffect, useState } from 'react';
import { api } from '@/lib/api.js';

const HOY = new Date().toISOString().slice(0, 10);

export default function Calculadora() {
  const [fecha, setFecha] = useState(HOY);
  const [dias, setDias] = useState(5);
  const [tipo, setTipo] = useState('habiles');
  const [motivo, setMotivo] = useState('');
  const [resultado, setResultado] = useState(null);
  const [error, setError] = useState('');
  const [cargando, setCargando] = useState(false);
  const [feriados, setFeriados] = useState([]);

  useEffect(() => {
    api('/api/plazos/feriados').then((d) => setFeriados(d.feriados)).catch(() => {});
  }, []);

  const calcular = async (event) => {
    event.preventDefault();
    setError('');
    setCargando(true);
    try {
      const data = await api('/api/plazos/calcular', {
        method: 'POST',
        body: { fecha_inicio: fecha, dias: Number(dias), tipo, motivo: motivo || null },
      });
      setResultado(data);
    } catch (err) {
      setError(err.message);
      setResultado(null);
    } finally {
      setCargando(false);
    }
  };

  return (
    <div className="stack">
      <section className="card card-pad">
        <span className="eyebrow">Agente de plazos procesales</span>
        <h1 className="card-title">Calculadora de plazos</h1>
        <p className="small muted">
          Cómputo en días hábiles con feriados cargados. Cada día descartado queda listado y el resultado
          declara sus supuestos para que el profesional los confirme.
        </p>
        <form onSubmit={calcular} style={{ marginTop: '0.9rem' }}>
          <div className="grid grid-3">
            <div>
              <label className="label" htmlFor="fecha">Fecha de inicio</label>
              <input id="fecha" type="date" value={fecha} onChange={(e) => setFecha(e.target.value)} required />
            </div>
            <div>
              <label className="label" htmlFor="dias">Días</label>
              <input id="dias" type="number" min="1" max="400" value={dias} onChange={(e) => setDias(e.target.value)} required />
            </div>
            <div>
              <label className="label" htmlFor="tipo">Tipo de cómputo</label>
              <select id="tipo" value={tipo} onChange={(e) => setTipo(e.target.value)}>
                <option value="habiles">Días hábiles</option>
                <option value="corridos">Días corridos</option>
              </select>
            </div>
          </div>
          <label className="label" htmlFor="motivo" style={{ display: 'block', marginTop: '0.6rem' }}>Motivo (opcional)</label>
          <input id="motivo" value={motivo} onChange={(e) => setMotivo(e.target.value)} placeholder="Traslado de la demanda, contestación…" />
          <button className="btn btn-primary" type="submit" disabled={cargando} style={{ marginTop: '0.8rem' }}>
            {cargando ? 'Calculando…' : 'Calcular vencimiento'}
          </button>
        </form>
        {error && <p className="small" style={{ color: 'hsl(var(--urgente))', marginTop: '0.7rem' }}>{error}</p>}
      </section>

      {resultado && (
        <section className="card card-pad">
          <div className="row-between">
            <span className="eyebrow">Resultado</span>
            <span className="pill pill-accent">{resultado.tipo === 'habiles' ? 'Días hábiles' : 'Días corridos'}</span>
          </div>
          <h2 className="card-title" style={{ fontSize: '1.4rem' }}>
            Vence el {resultado.fecha_vencimiento} ({resultado.dia_semana})
          </h2>
          <p className="small muted">
            Inicio {resultado.fecha_inicio} · {resultado.dias} días {resultado.motivo ? `· ${resultado.motivo}` : ''}
          </p>

          {resultado.dias_descartados.length > 0 && (
            <>
              <h3 className="eyebrow" style={{ marginTop: '0.9rem' }}>Días no computados</h3>
              <table className="table">
                <thead>
                  <tr><th>Fecha</th><th>Día</th><th>Motivo</th></tr>
                </thead>
                <tbody>
                  {resultado.dias_descartados.map((d) => (
                    <tr key={d.fecha}><td className="mono">{d.fecha}</td><td>{d.dia}</td><td>{d.motivo}</td></tr>
                  ))}
                </tbody>
              </table>
            </>
          )}

          <h3 className="eyebrow" style={{ marginTop: '0.9rem' }}>Supuestos declarados</h3>
          <ul className="small muted" style={{ margin: 0, paddingLeft: '1.1rem' }}>
            {resultado.supuestos.map((s) => <li key={s}>{s}</li>)}
          </ul>
        </section>
      )}

      <section className="card card-pad">
        <span className="eyebrow">Feriados cargados</span>
        <div className="grid grid-3" style={{ marginTop: '0.5rem' }}>
          {feriados.map((f) => (
            <div key={f.fecha} className="kv-row">
              <span className="mono small">{f.fecha}</span>
              <span className="small muted">{f.nombre}</span>
            </div>
          ))}
        </div>
        <p className="small muted" style={{ marginTop: '0.7rem' }}>
          La feria judicial y las suspensiones por acordada deben cargarse como feriados por la
          administración; el cálculo no las presume.
        </p>
      </section>
    </div>
  );
}
