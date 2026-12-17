import { useEffect, useState } from 'react';
import { api } from '@/lib/api.js';
import { useAuth } from '@/lib/auth.jsx';

const ESTADOS = {
  BORRADOR: 'BORRADOR',
  PENDIENTE_REVISION: 'Pendiente de revisión',
  APROBADO: 'Aprobado',
  RECHAZADO: 'Rechazado',
};

export default function Redactor() {
  const { user } = useAuth();
  const puedeAprobar = user && ['ADMIN', 'ABOGADO'].includes(user.rol);
  const [plantillas, setPlantillas] = useState([]);
  const [expedientes, setExpedientes] = useState([]);
  const [borradores, setBorradores] = useState([]);
  const [plantillaId, setPlantillaId] = useState('p1');
  const [hechos, setHechos] = useState('');
  const [expedienteId, setExpedienteId] = useState('');
  const [generado, setGenerado] = useState(null);
  const [detalle, setDetalle] = useState(null);
  const [error, setError] = useState('');
  const [aviso, setAviso] = useState('');
  const [ocupado, setOcupado] = useState(false);

  const cargarBorradores = () => api('/api/borradores').then((d) => setBorradores(d.borradores)).catch(() => {});

  useEffect(() => {
    api('/api/plantillas').then((d) => setPlantillas(d.plantillas)).catch((e) => setError(e.message));
    api('/api/expedientes').then((d) => setExpedientes(d.expedientes)).catch(() => {});
    cargarBorradores();
  }, []);

  const plantilla = plantillas.find((p) => p.id === plantillaId);

  const generar = async (event) => {
    event.preventDefault();
    setError('');
    setAviso('');
    setOcupado(true);
    try {
      const data = await api('/api/borradores', {
        method: 'POST',
        body: {
          plantilla_id: plantillaId,
          hechos,
          expediente_id: expedienteId ? Number(expedienteId) : null,
        },
      });
      setGenerado(data);
      setDetalle(null);
      await cargarBorradores();
      setAviso(`Borrador #${data.id} generado y enviado a revisión.`);
    } catch (err) {
      setError(err.message);
    } finally {
      setOcupado(false);
    }
  };

  const abrir = async (id) => {
    setError('');
    try {
      setDetalle(await api(`/api/borradores/${id}`));
      setGenerado(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const decidir = async (id, decision) => {
    setError('');
    setOcupado(true);
    try {
      const data = await api(`/api/borradores/${id}/aprobar`, {
        method: 'POST',
        body: { decision, comentario: decision === 'APROBADO' ? 'Revisado en plataforma' : 'Devuelto para corrección' },
      });
      setAviso(`${data.nota} Estado: ${data.estado}.`);
      await cargarBorradores();
      await abrir(id);
    } catch (err) {
      setError(err.message);
    } finally {
      setOcupado(false);
    }
  };

  const presentar = async (id) => {
    setError('');
    try {
      await api(`/api/borradores/${id}/presentar`, { method: 'POST' });
    } catch (err) {
      setAviso(err.message);
    }
  };

  const actual = detalle || generado;
  const contenidoVisible = actual?.contenido;
  const validacionVisible = actual?.validacion;

  return (
    <div className="stack">
      <section className="card card-pad">
        <span className="eyebrow">Redacción asistida</span>
        <h1 className="card-title">Redactor judicial</h1>
        <p className="small muted">
          Los borradores se arman sobre plantillas aprobadas y pasajes recuperados del corpus. Los campos
          que faltan quedan marcados como PENDIENTES y ningún escrito se presenta automáticamente.
        </p>
        {error && <p className="small" style={{ color: 'hsl(var(--urgente))' }}>{error}</p>}
        {aviso && <p className="small" style={{ color: 'hsl(var(--exito))' }}>{aviso}</p>}
      </section>

      <section className="card card-pad">
        <form onSubmit={generar}>
          <div className="grid grid-2">
            <div>
              <label className="label" htmlFor="plantilla">Plantilla</label>
              <select id="plantilla" value={plantillaId} onChange={(e) => setPlantillaId(e.target.value)}>
                {plantillas.map((p) => <option key={p.id} value={p.id}>{p.nombre} · {p.fuero}</option>)}
              </select>
            </div>
            <div>
              <label className="label" htmlFor="expediente">Expediente (opcional)</label>
              <select id="expediente" value={expedienteId} onChange={(e) => setExpedienteId(e.target.value)}>
                <option value="">Sin expediente asociado</option>
                {expedientes.map((e) => <option key={e.id} value={e.id}>{e.caratula}</option>)}
              </select>
            </div>
          </div>
          <label className="label" htmlFor="hechos" style={{ display: 'block', marginTop: '0.6rem' }}>
            Relato de hechos
          </label>
          <textarea
            id="hechos"
            value={hechos}
            onChange={(e) => setHechos(e.target.value)}
            placeholder="Fechas, partes, relación laboral o hechos relevantes…"
          />
          <button className="btn btn-primary" type="submit" disabled={ocupado || !puedeAprobar} style={{ marginTop: '0.7rem' }}>
            {ocupado ? 'Generando…' : 'Generar borrador'}
          </button>
          {!puedeAprobar && (
            <p className="small muted" style={{ marginTop: '0.5rem' }}>
              Su perfil puede consultar borradores, pero la generación y la aprobación requieren perfil de abogado.
            </p>
          )}
        </form>

        {plantilla && (
          <div style={{ marginTop: '0.8rem' }}>
            <span className="eyebrow">Estructura de la plantilla</span>
            <ol className="small muted" style={{ margin: '0.3rem 0 0', paddingLeft: '1.1rem' }}>
              {plantilla.estructura.map((s) => <li key={s}>{s}</li>)}
            </ol>
          </div>
        )}
      </section>

      {contenidoVisible && (
        <section className="card card-pad">
          <div className="row-between">
            <span className="eyebrow">Borrador</span>
            {validacionVisible && (
              <span className={`pill ${validacionVisible.apto_para_revision ? 'pill-accent' : 'pill-urgente'}`}>
                {validacionVisible.apto_para_revision ? 'Estructura completa' : 'Faltan secciones'}
              </span>
            )}
          </div>
          <pre className="small" style={{ whiteSpace: 'pre-wrap', marginTop: '0.5rem' }}>{contenidoVisible}</pre>

          {validacionVisible && (
            <div style={{ marginTop: '0.7rem' }}>
              <h3 className="eyebrow">Validación formal</h3>
              <p className="small muted">{validacionVisible.nota}</p>
              {validacionVisible.secciones_faltantes.length > 0 && (
                <p className="small" style={{ color: 'hsl(var(--urgente))' }}>
                  Secciones faltantes: {validacionVisible.secciones_faltantes.join(' · ')}
                </p>
              )}
              {validacionVisible.campos_pendientes.length > 0 && (
                <p className="small" style={{ color: 'hsl(var(--oro))' }}>
                  Campos pendientes: {validacionVisible.campos_pendientes.length}
                </p>
              )}
            </div>
          )}

          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginTop: '0.8rem' }}>
            {actual && (
              <button className="btn btn-sm btn-outline" type="button" onClick={() => presentar(actual.id)}>
                Intentar presentar
              </button>
            )}
            {actual && puedeAprobar && actual.estado !== 'APROBADO' && (
              <>
                <button className="btn btn-sm btn-primary" type="button" disabled={ocupado}
                  onClick={() => decidir(actual.id, 'APROBADO')}>Aprobar</button>
                <button className="btn btn-sm btn-outline" type="button" disabled={ocupado}
                  onClick={() => decidir(actual.id, 'RECHAZADO')}>Rechazar</button>
              </>
            )}
          </div>
        </section>
      )}

      <section className="card card-pad">
        <span className="eyebrow">Borradores ({borradores.length})</span>
        {borradores.length === 0 ? (
          <p className="small muted" style={{ marginTop: '0.5rem' }}>Todavía no hay borradores.</p>
        ) : (
          <table className="table" style={{ marginTop: '0.5rem' }}>
            <thead>
              <tr><th>#</th><th>Plantilla</th><th>Estado</th><th>Creado por</th><th>Aprobado por</th><th></th></tr>
            </thead>
            <tbody>
              {borradores.map((b) => (
                <tr key={b.id}>
                  <td className="mono">{b.id}</td>
                  <td>{b.plantilla}</td>
                  <td className="small">{ESTADOS[b.estado] || b.estado}</td>
                  <td className="small">{b.creado_por}</td>
                  <td className="small">{b.aprobado_por || '—'}</td>
                  <td>
                    <button className="btn btn-sm btn-outline" type="button" onClick={() => abrir(b.id)}>Ver</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  );
}
