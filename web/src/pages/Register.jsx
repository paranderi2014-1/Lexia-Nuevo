import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '@/lib/auth.jsx';

export default function Register() {
  const { registro } = useAuth();
  const navigate = useNavigate();
  const [nombre, setNombre] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [enviando, setEnviando] = useState(false);

  const crear = async (event) => {
    event.preventDefault();
    setError('');
    setEnviando(true);
    try {
      await registro(email.trim(), password, nombre.trim());
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setEnviando(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-box">
        <div className="auth-brand">
          <div className="auth-logo">⚖️</div>
          <strong>LexIAParaguay</strong>
          <span className="eyebrow">Asistente Jurídico Paraguayo</span>
          <h1>Crear una cuenta</h1>
          <p className="small muted">Registrate para acceder al panel jurídico</p>
        </div>
        <form className="card card-pad" onSubmit={crear}>
          <label className="label" htmlFor="nombre">Nombre y apellido</label>
          <input id="nombre" required value={nombre} onChange={(e) => setNombre(e.target.value)} placeholder="Abg. Nombre Apellido" />
          <label className="label" htmlFor="email" style={{ display: 'block', marginTop: '0.7rem' }}>Correo electrónico</label>
          <input id="email" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="usted@estudio.com.py" />
          <label className="label" htmlFor="pass" style={{ display: 'block', marginTop: '0.7rem' }}>Contraseña</label>
          <input id="pass" type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Mínimo 8 caracteres" />
          {error && (
            <p className="small" style={{ color: 'hsl(var(--urgente))', margin: '0.7rem 0 0' }} role="alert">{error}</p>
          )}
          <button className="btn btn-primary btn-lg" type="submit" disabled={enviando} style={{ width: '100%', marginTop: '1rem' }}>
            {enviando ? 'Creando cuenta…' : 'Crear cuenta'}
          </button>
          <p className="small muted" style={{ textAlign: 'center', margin: '1rem 0 0' }}>
            ¿Ya tienes cuenta? <Link to="/login" className="link">Ingresar</Link>
          </p>
        </form>
        <p className="small muted" style={{ textAlign: 'center', marginTop: '1rem' }}>
          Las cuentas nuevas se crean con perfil de consulta. El alta como abogado la habilita la administración.
        </p>
      </div>
    </div>
  );
}
