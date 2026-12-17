import { useEffect, useState } from 'react';
import { Send } from 'lucide-react';
import { api } from '@/lib/api.js';

const SUGERENCIAS = [
  '¿Qué indemnización corresponde por despido injustificado?',
  '¿Cuándo procede la acción de amparo?',
  'Plazo para contestar la demanda (art. 148 CPC)',
  '¿Qué dice el Código Civil sobre la usucapión?',
];

const ETIQUETAS = {
  fuente_oficial: { texto: 'Fuente oficial', color: 'hsl(var(--accent))' },
  interpretacion: { texto: 'Interpretación', color: 'hsl(var(--oro))' },
  inferencia_ia: { texto: 'Inferencia de IA', color: 'hsl(var(--oro))' },
  insuficiente: { texto: 'Información insuficiente', color: 'hsl(var(--urgente))' },
  control: { texto: 'Control', color: 'hsl(var(--muted-foreground))' },
  clasificacion: { texto: 'Clasificación', color: 'hsl(var(--muted-foreground))' },
};

const CONFIANZA = {
  media: { clase: 'pill pill-accent', texto: 'Confianza media' },
  baja: { clase: 'pill pill-oro', texto: 'Confianza baja' },
  insuficiente: { clase: 'pill pill-urgente', texto: 'Sin respaldo suficiente' },
};

function RespuestaAgente({ data }) {
  const { respuesta, verificacion, plan, generacion } = data;
  const confianza = CONFIANZA[verificacion.nivel_confianza] || CONFIANZA.baja;

  return (
    <div className="stack-sm" style={{ width: '100%' }}>
      <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
        <span className={confianza.clase}>{confianza.texto}</span>
        <span className="pill">
          {generacion === 'gemini' ? 'Motor generativo activo' : 'Modo recuperación documental'}
        </span>
        <span className="pill pill-urgente">Requiere revisión profesional</span>
      </div>

      <p className="small" style={{ margin: '0.4rem 0 0' }}>{respuesta.resumen}</p>

      <details className="card card-pad" style={{ padding: '0.6rem 0.8rem' }} open>
        <summary className="small" style={{ cursor: 'pointer' }}>
          Plan de ejecución ({plan.length} pasos)
        </summary>
        <ol className="small muted" style={{ margin: '0.5rem 0 0', paddingLeft: '1.1rem' }}>
          {plan.map((paso) => (
            <li key={paso.orden}>
              <strong>{paso.agente}</strong> · {paso.estado} · {paso.resumen}
            </li>
          ))}
        </ol>
      </details>

      {respuesta.secciones.map((seccion) => (
        <div key={seccion.titulo} className="card card-pad" style={{ padding: '0.75rem 0.9rem' }}>
          <div className="row-between" style={{ marginBottom: '0.4rem' }}>
            <strong className="small">{seccion.titulo}</strong>
            <span className="pill" style={{ color: (ETIQUETAS[seccion.etiqueta] || {}).color }}>
              {(ETIQUETAS[seccion.etiqueta] || { texto: seccion.etiqueta }).texto}
            </span>
          </div>
          {seccion.parrafos.map((parrafo, index) => (
            <p
              key={`${seccion.titulo}-${index}`}
              className="small"
              style={{
                margin: '0.35rem 0',
                paddingLeft: '0.6rem',
                borderLeft: `3px solid ${(ETIQUETAS[parrafo.tipo] || {}).color || 'hsl(var(--border))'}`,
              }}
            >
              {parrafo.texto}
            </p>
          ))}
        </div>
      ))}

      <div className="card card-pad" style={{ padding: '0.75rem 0.9rem' }}>
        <strong className="small">Verificación</strong>
        <p className="small muted" style={{ margin: '0.3rem 0' }}>
          {verificacion.citas.length === 0
            ? 'La respuesta no contiene citas normativas que verificar.'
            : `${verificacion.citas.filter((c) => c.verificada).length} de ${verificacion.citas.length} citas localizadas en el corpus.`}
        </p>
        {verificacion.citas.length > 0 && (
          <table className="table">
            <thead>
              <tr><th>Referencia</th><th>Estado</th><th>Detalle</th></tr>
            </thead>
            <tbody>
              {verificacion.citas.map((cita) => (
                <tr key={`${cita.tipo}-${cita.valor}`}>
                  <td>{cita.valor}</td>
                  <td>{cita.verificada ? 'Localizada' : 'Sin respaldo local'}</td>
                  <td className="small muted">{cita.detalle}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {verificacion.alucinaciones.hallazgos.length > 0 && (
          <ul className="small" style={{ margin: '0.5rem 0 0', paddingLeft: '1.1rem', color: 'hsl(var(--urgente))' }}>
            {verificacion.alucinaciones.hallazgos.map((h, i) => <li key={i}>{h.detalle}</li>)}
          </ul>
        )}
        {verificacion.fuentes.hallazgos.length > 0 && (
          <ul className="small muted" style={{ margin: '0.4rem 0 0', paddingLeft: '1.1rem' }}>
            {verificacion.fuentes.hallazgos.map((h, i) => <li key={i}>{h.detalle}</li>)}
          </ul>
        )}
      </div>

      {respuesta.fuentes.length > 0 && (
        <div className="card card-pad" style={{ padding: '0.75rem 0.9rem' }}>
          <strong className="small">Fuentes ({respuesta.fuentes.length})</strong>
          <ul className="small" style={{ margin: '0.4rem 0 0', paddingLeft: '1.1rem' }}>
            {respuesta.fuentes.map((fuente) => (
              <li key={`${fuente.source_id}-${fuente.pasaje?.slice(0, 12)}`}>
                {fuente.norma || fuente.titulo} {fuente.articulo ? `— ${fuente.articulo}` : ''}{' '}
                {fuente.fuente_url && (
                  <a className="link mono" href={fuente.fuente_url} target="_blank" rel="noreferrer">
                    fuente oficial
                  </a>
                )}{' '}
                <span className="muted">({fuente.estado_vigencia})</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="card card-pad" style={{ padding: '0.75rem 0.9rem' }}>
        <strong className="small">Siguientes pasos</strong>
        <ol className="small muted" style={{ margin: '0.3rem 0 0', paddingLeft: '1.1rem' }}>
          {respuesta.siguientes_pasos.map((paso) => <li key={paso}>{paso}</li>)}
        </ol>
      </div>
    </div>
  );
}

export default function Chat() {
  const [mensajes, setMensajes] = useState([
    {
      id: 'b0',
      role: 'bot',
      texto:
        'Soy el núcleo de investigación jurídica de LEX IA PARAGUAY. Consulto el corpus paraguayo, ' +
        'verifico cada cita contra la fuente y registro el flujo completo. ¿Qué necesitás analizar?',
    },
  ]);
  const [texto, setTexto] = useState('');
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState('');
  const [salud, setSalud] = useState(null);

  useEffect(() => {
    api('/api/salud').then(setSalud).catch(() => {});
  }, []);

  const enviar = async (valor) => {
    const consulta = (valor ?? texto).trim();
    if (!consulta || cargando) return;
    setError('');
    setMensajes((lista) => [...lista, { id: `u-${Date.now()}`, role: 'user', texto: consulta }]);
    setTexto('');
    setCargando(true);
    try {
      const data = await api('/api/consultas', { method: 'POST', body: { consulta } });
      setMensajes((lista) => [...lista, { id: `b-${Date.now()}`, role: 'bot', data }]);
    } catch (err) {
      setError(err.message);
    } finally {
      setCargando(false);
    }
  };

  return (
    <div className="chat-shell">
      <div className="card chat-card">
        <div className="chat-head">
          <span className="eyebrow">Núcleo multiagente</span>
          <h1 className="card-title" style={{ fontSize: '1.1rem' }}>Chat Ley Py</h1>
          <p className="small muted" style={{ margin: '0.15rem 0 0' }}>
            Orquestador + investigación normativa + jurisprudencia + verificación de citas.
            {salud && ` Corpus: ${salud.corpus.fuentes} fuentes, ${salud.corpus.pasajes} pasajes.`}
          </p>
        </div>

        <div className="chat-scroll">
          {mensajes.map((m) => (
            <div key={m.id} className={`msg-row ${m.role === 'user' ? 'user-row' : ''}`}>
              {m.role === 'user' ? (
                <div className="msg user">{m.texto}</div>
              ) : m.data ? (
                <div style={{ width: '100%' }}><RespuestaAgente data={m.data} /></div>
              ) : (
                <div className="msg bot">{m.texto}</div>
              )}
            </div>
          ))}
          {cargando && <p className="small muted">El orquestador está recuperando y verificando fuentes…</p>}
          {error && <p className="small" style={{ color: 'hsl(var(--urgente))' }}>{error}</p>}
        </div>

        <div className="chat-sugerencias">
          {SUGERENCIAS.map((s) => (
            <button key={s} type="button" className="suggestion" onClick={() => enviar(s)} disabled={cargando}>
              {s}
            </button>
          ))}
        </div>

        <form className="chat-form" onSubmit={(e) => { e.preventDefault(); enviar(); }}>
          <input
            value={texto}
            onChange={(e) => setTexto(e.target.value)}
            placeholder="Escribí tu consulta jurídica…"
            disabled={cargando}
          />
          <button className="btn btn-primary" type="submit" disabled={cargando} style={{ padding: '0 1rem' }}>
            <Send size={16} />
          </button>
        </form>
      </div>
    </div>
  );
}
