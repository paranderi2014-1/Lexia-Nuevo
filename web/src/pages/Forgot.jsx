import { useState } from 'react';
import { Link } from 'react-router-dom';

export default function Forgot() {
  const [email, setEmail] = useState('');
  const [enviado, setEnviado] = useState(false);

  return (
    <div className="auth-page">
      <div className="auth-box">
        <div className="auth-brand">
          <div className="auth-logo">⚖️</div>
          <strong>LexIAParaguay</strong>
          <span className="eyebrow">Asistente Jurídico Paraguayo</span>
          <h1>Recuperar contraseña</h1>
          <p className="small muted">Te enviamos un enlace para restablecerla</p>
        </div>
        <form className="card card-pad" onSubmit={(e) => { e.preventDefault(); setEmail(email.trim()); setEnviado(true); }}>
          <label className="label" htmlFor="email">Correo electrónico</label>
          <input id="email" type="email" required value={email} placeholder="usted@estudio.com.py" onChange={(e) => setEmail(e.target.value)} />
          <button className="btn btn-primary btn-lg" type="submit" style={{ width: '100%', marginTop: '1rem' }}>Enviar enlace</button>
          {enviado && <p className="small muted" style={{ marginTop: '0.8rem' }}>Si el correo está registrado, enviamos el enlace de recuperación.</p>}
          <p className="small muted" style={{ textAlign: 'center', margin: '1rem 0 0' }}><Link to="/login" className="link">Volver al ingreso</Link></p>
        </form>
      </div>
    </div>
  );
}
