import { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '@/lib/auth.jsx';

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [email, setEmail] = useState('');
  const destino = params.get('returnTo') || '/dashboard';
  const entrar = (e) => {
    e.preventDefault();
    login(email || 'abg@lexiapy.com');
    navigate(destino, { replace: true });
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
          <button type="button" className="install-btn">Instalar aplicación</button>
        </div>
        <form className="card card-pad" onSubmit={(e) => { e.preventDefault(); login(email || 'abg@lexiapy.com'); navigate(destino, { replace: true }); }}>
          <label className="label" htmlFor="email">Correo electrónico</label>
          <input id="email" type="email" placeholder="usted@estudio.com.py" value={email} onChange={(e) => setEmail(e.target.value)} />
          <div className="row-between" style={{ margin: '0.7rem 0 0.3rem' }}>
            <label className="label" htmlFor="pass">Contraseña</label>
            <Link to="/forgot-password" className="small link">¿Olvidó su contraseña?</Link>
          </div>
          <input id="pass" type="password" placeholder="••••••••" />
          <button className="btn btn-primary btn-lg" type="submit" style={{ width: '100%', marginTop: '1rem' }}>Ingresar</button>
          <p className="small muted" style={{ textAlign: 'center', margin: '0.85rem 0 0.6rem' }}>o</p>
          <button type="button" className="btn btn-outline" style={{ width: '100%' }} onClick={() => { login('cuenta.google@lexiapy.com'); navigate(destino, { replace: true }); }}>Continuar con Google</button>
          <p className="small muted" style={{ textAlign: 'center', margin: '1rem 0 0' }}>¿No tienes cuenta? <Link to="/register" className="link">Crear una</Link></p>
        </form>
        <p className="small muted" style={{ textAlign: 'center', marginTop: '1rem' }}>Acceso restringido a operadores del derecho matriculados.</p>
      </div>
    </div>
  );
}
