import { useEffect, useState } from 'react';
import { api } from '@/lib/api.js';
import { FUEROS } from '@/lib/data.js';

export default function Expedientes() {
  const [expedientes, setExpedientes] = useState([]);
  const [seleccionado, setSeleccionado] = useState(null);
  const [documentos, setDocumentos] = useState([]);
  const [analisis, setAnalisis] = useState(null);
  const [consulta, setConsulta] = useState('');
  const [respuesta, setRespuesta] = useState(null);
  const [error, setError] = useState('');
  const [aviso, setAviso] = useState('');
  const [ocupado, setOcupado] = useState(false);
  const [form, setForm] = useState({
    caratula: '', numero: '', juzgado: '', fuero: FUEROS[0], cliente: '', proximo_vencimiento: '',
  });

  const cargarExpedientes = () =>
    api('/api/expedientes').then((d) => setExpedientes(d.expedientes)).catch((e) => setError(e.message));

  useEffect(() => { cargarExpedientes(); }, []);

  const abrir = async (expediente) => {
    setSeleccionado(expediente);
    setAnalisis(null);
    setRespuesta(null);
    setError('');
    try {
      const data = await api(`/api/expedientes/${expediente.id}/documentos`);
      setDocumentos(data.documentos);
    } catch (err) {
      setError(err.message);
    }
  };

  const crear = async (event) => {
    event.preventDefault();
    setError('');
    setOcupado(true);
    try {
      await api('/api/expedientes', {
        method: 'POST',
        body: {
          caratula: form.caratula,
          numero: form.numero || null,
          juzgado: form.juzgado || null,
          fuero: form.fuero,
          cliente: form.cliente || null,
          proximo_vencimiento: form.proximo_vencimiento || null,
        },
      });
      setForm({ caratula: '', numero: '', juzgado: '', fuero: FUEROS[0], cliente: '', proximo_vencimiento: '' });
      setAviso('Expediente creado.');
      await cargarExpedientes();
    } catch (err) {
      setError(err.message);
    } finally {
      setOcupado(false);
    }
  };

  const subir = async (event) => {
    event.preventDefault();
    const archivo = event.target.elements.archivo.files[0];
    if (!archivo || !seleccionado) return;
    setError('');
    setAviso('');
    setOcupado(true);
    const formData = new FormData();
    formData.append('archivo', archivo);
    try {
      const data = await api(`/api/expedientes/${seleccionado.id}/documentos`, { method: 'POST', form: formData });
      setAviso(data.duplicado
        ? 'Ese archivo ya estaba cargado (mismo hash).'
        : `Documento cargado: ${data.estado}. ${data.detalle || ''}`);
      event.target.reset();
      await abrir(seleccionado);
    } catch (err) {
      setError(err.message);
    } finally {
      setOcupado(false);
    }
  };

  const analizar = async (docId) => {
    setError('');
    setOcupado(true);
    try {
      setAnalisis(await api(`/api/documentos/${docId}/analisis`, { method: 'POST' }));
      setRespuesta(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setOcupado(false);
    }
  };

  const preguntar = async (event) => {
    event.preventDefault();
    if (!analisis || !consulta.trim()) return;
    setError('');
    setOcupado(true);
    try {
      setRespuesta(await api(`/api/documentos/${analisis.documento.id}/consulta`, {
        method: 'POST',
        body: { pregunta: consulta.trim() },
      }));
      setConsulta('');
    } catch (err) {
      setError(err.message);
    } finally {
      setOcupado(false);
    }
  };

  return (
    <div className="stack">
      <section className="card card-pad">
        <span className="eyebrow">Expedientes y documentos</span>
        <h1 className="card-title">Análisis documental</h1>
        <p className="small muted">
          PDF con capa de texto, DOCX y TXT. El análisis es extractivo: cronología, montos y señales a
          revisar, con la página de origen de cada dato.
        </p>
        {error && <p className="small" style={{ color: 'hsl(var(--urgente))' }}>{error}</p>}
        {aviso && <p className="small" style={{ color: 'hsl(var(--exito))' }}>{aviso}</p>}
      </section>

      <section className="card card-pad">
        <span className="eyebrow">Nuevo expediente</span>
        <form onSubmit={crear} style={{ marginTop: '0.5rem' }}>
          <div className="grid grid-3">
            <div>
              <label className="label" htmlFor="caratula">Carátula</label>
              <input id="caratula" required value={form.caratula}
                onChange={(e) => setForm({ ...form, caratula: e.target.value })}
                placeholder="Pérez c/ Empresa S.A. s/ Indemnización" />
            </div>
            <div>
              <label className="label" htmlFor="numero">Número</label>
              <input id="numero" value={form.numero}
                onChange={(e) => setForm({ ...form, numero: e.target.value })} placeholder="1.234/2026" />
            </div>
            <div>
              <label className="label" htmlFor="juzgado">Juzgado</label>
              <input id="juzgado" value={form.juzgado}
                onChange={(e) => setForm({ ...form, juzgado: e.target.value })} placeholder="Juzgado de Primera Instancia" />
            </div>
            <div>
              <label className="label" htmlFor="fuero">Fuero</label>
              <select id="fuero" value={form.fuero} onChange={(e) => setForm({ ...form, fuero: e.target.value })}>
                {FUEROS.map((f) => <option key={f}>{f}</option>)}
              </select>
            </div>
            <div>
              <label className="label" htmlFor="cliente">Cliente</label>
              <input id="cliente" value={form.cliente}
                onChange={(e) => setForm({ ...form, cliente: e.target.value })} placeholder="Nombre del cliente" />
            </div>
            <div>
              <label className="label" htmlFor="vencimiento">Próximo vencimiento</label>
              <input id="vencimiento" type="date" value={form.proximo_vencimiento}
                onChange={(e) => setForm({ ...form, proximo_vencimiento: e.target.value })} />
            </div>
          </div>
          <button className="btn btn-primary" type="submit" disabled={ocupado} style={{ marginTop: '0.7rem' }}>
            Crear expediente
          </button>
        </form>
      </section>

      <section className="card card-pad">
        <div className="row-between">
          <span className="eyebrow">Expedientes ({expedientes.length})</span>
        </div>
        {expedientes.length === 0 ? (
          <p className="small muted" style={{ marginTop: '0.5rem' }}>
            Sin expedientes todavía. Creá uno arriba para cargar documentos y analizarlos.
          </p>
        ) : (
          <div className="grid grid-2" style={{ marginTop: '0.6rem' }}>
            {expedientes.map((exp) => (
              <button
                key={exp.id}
                type="button"
                className="item-card"
                style={{ textAlign: 'left', cursor: 'pointer', borderColor: seleccionado?.id === exp.id ? 'hsl(var(--accent))' : undefined }}
                onClick={() => abrir(exp)}
              >
                <strong>{exp.caratula}</strong>
                <span className="small muted" style={{ display: 'block', marginTop: 4 }}>
                  {exp.numero || 'sin número'} · {exp.fuero} · {exp.estado}
                </span>
                <span className="small muted" style={{ display: 'block' }}>
                  {exp.documentos} documento(s){exp.proximo_vencimiento ? ` · vence ${exp.proximo_vencimiento}` : ''}
                </span>
              </button>
            ))}
          </div>
        )}
      </section>

      {seleccionado && (
        <section className="card card-pad">
          <span className="eyebrow">Documentos de {seleccionado.caratula}</span>
          <form onSubmit={subir} style={{ marginTop: '0.5rem', display: 'flex', gap: '0.6rem', flexWrap: 'wrap', alignItems: 'end' }}>
            <div style={{ flex: 1, minWidth: 220 }}>
              <label className="label" htmlFor="archivo">Archivo (PDF, DOCX o TXT)</label>
              <input id="archivo" type="file" accept=".pdf,.docx,.txt,.md" required />
            </div>
            <button className="btn btn-primary" type="submit" disabled={ocupado}>Cargar documento</button>
          </form>

          {documentos.length > 0 && (
            <table className="table" style={{ marginTop: '0.7rem' }}>
              <thead>
                <tr><th>Documento</th><th>Estado</th><th>Páginas</th><th>Método</th><th></th></tr>
              </thead>
              <tbody>
                {documentos.map((doc) => (
                  <tr key={doc.id}>
                    <td>{doc.nombre}</td>
                    <td className="small">{doc.estado}</td>
                    <td className="mono">{doc.pages ?? '—'}</td>
                    <td className="small mono">{doc.metodo_extraccion || '—'}</td>
                    <td>
                      <button className="btn btn-sm btn-outline" type="button" disabled={ocupado}
                        onClick={() => analizar(doc.id)}>
                        Analizar
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      )}

      {analisis && (
        <section className="card card-pad">
          <div className="row-between">
            <span className="eyebrow">Análisis de {analisis.documento.nombre}</span>
            <span className="pill">{analisis.pasajes_analizados} pasajes</span>
          </div>
          <p className="small muted" style={{ marginTop: '0.4rem' }}>{analisis.nota}</p>

          <h3 className="eyebrow" style={{ marginTop: '0.8rem' }}>Cronología</h3>
          {analisis.cronologia.length === 0 ? (
            <p className="small muted">No se detectaron fechas.</p>
          ) : (
            <table className="table">
              <thead><tr><th>Fecha</th><th>Página</th><th>Contexto</th></tr></thead>
              <tbody>
                {analisis.cronologia.map((evento, i) => (
                  <tr key={`${evento.fecha}-${i}`}>
                    <td className="mono">{evento.fecha}</td>
                    <td className="mono">{evento.pagina ?? '—'}</td>
                    <td className="small">{evento.contexto}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          <h3 className="eyebrow" style={{ marginTop: '0.8rem' }}>Datos clave</h3>
          <p className="small">
            Montos: {analisis.datos_clave.montos.length === 0 ? 'sin detección' :
              analisis.datos_clave.montos.map((m) => `${m.valor} (pág. ${m.pagina ?? '—'})`).join(' · ')}
          </p>
          <p className="small">
            Expedientes: {analisis.datos_clave.expedientes.length === 0 ? 'sin detección' :
              analisis.datos_clave.expedientes.map((e) => e.numero).join(' · ')}
          </p>

          <h3 className="eyebrow" style={{ marginTop: '0.8rem' }}>Señales de contradicción</h3>
          {analisis.contradicciones.length === 0 ? (
            <p className="small muted">Sin señales detectadas por la heurística.</p>
          ) : (
            <ul className="small" style={{ margin: 0, paddingLeft: '1.1rem', color: 'hsl(var(--oro))' }}>
              {analisis.contradicciones.map((c, i) => <li key={i}>{c.detalle}</li>)}
            </ul>
          )}

          <h3 className="eyebrow" style={{ marginTop: '0.8rem' }}>Vacíos de información</h3>
          <ul className="small muted" style={{ margin: 0, paddingLeft: '1.1rem' }}>
            {analisis.vacios.map((v) => <li key={v}>{v}</li>)}
          </ul>

          <h3 className="eyebrow" style={{ marginTop: '0.8rem' }}>Resumen extractivo</h3>
          <pre className="small" style={{ whiteSpace: 'pre-wrap', margin: 0 }}>{analisis.resumen}</pre>

          <form onSubmit={preguntar} style={{ marginTop: '0.9rem', display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
            <input
              value={consulta}
              onChange={(e) => setConsulta(e.target.value)}
              placeholder="Preguntá sobre este documento…"
              style={{ flex: 1, minWidth: 220 }}
            />
            <button className="btn btn-primary" type="submit" disabled={ocupado}>Consultar documento</button>
          </form>

          {respuesta && (
            <div style={{ marginTop: '0.7rem' }}>
              <p className="small">{respuesta.respuesta}</p>
              {respuesta.pasajes.map((p, i) => (
                <p key={i} className="small muted" style={{ borderLeft: '3px solid hsl(var(--accent))', paddingLeft: '0.6rem' }}>
                  (pág. {p.pagina ?? '—'}) {p.texto}
                </p>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}
