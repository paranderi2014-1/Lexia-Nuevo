import { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '@/lib/auth.jsx';

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [enviando, setEnviando] = useState(false);
  const destino = params.get('returnTo') || '/dashboard';

  const entrar = async (event) => {
    event.preventDefault();
    setError('');
    setEnviando(true);
    try {
      await login(email.trim(), password);
      navigate(destino, { replace: true });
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
          <h1>Iniciar sesión</h1>
          <p className="small muted">Accedé a tu panel jurídico</p>
        </div>
        <form className="card card-pad" onSubmit={entrar}>
          <label className="label" htmlFor="email">Correo electrónico</label>
          <input
            id="email"
            type="email"
            required
            autoComplete="username"
            placeholder="usted@estudio.com.py"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
          <div className="row-between" style={{ margin: '0.7rem 0 0.3rem' }}>
            <label className="label" htmlFor="pass">Contraseña</label>
            <Link to="/forgot-password" className="small link">¿Olvidó su contraseña?</Link>
          </div>
          <input
            id="pass"
            type="password"
            required
            autoComplete="current-password"
            placeholder="••••••••"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          {error && (
            <p className="small" style={{ color: 'hsl(var(--urgente))', margin: '0.7rem 0 0' }} role="alert">
              {error}
            </p>
          )}
          <button className="btn btn-primary btn-lg" type="submit" disabled={enviando} style={{ width: '100%', marginTop: '1rem' }}>
            {enviando ? 'Verificando…' : 'Ingresar'}
          </button>
          <p className="small muted" style={{ textAlign: 'center', margin: '1rem 0 0' }}>
            ¿No tienes cuenta? <Link to="/register" className="link">Crear una</Link>
          </p>
        </form>
        <p className="small muted" style={{ textAlign: 'center', marginTop: '1rem' }}>
          Acceso restringido a operadores del derecho matriculados. Las consultas quedan auditadas.
        </p>
      </div>
    </div>
  );
}
