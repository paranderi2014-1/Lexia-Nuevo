import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '@/lib/auth.jsx';

export default function Register() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [nombre, setNombre] = useState('');
  const [email, setEmail] = useState('');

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
        <form className="card card-pad" onSubmit={(e) => { e.preventDefault(); login(email || 'nuevo@lexiapy.com', nombre); navigate('/dashboard', { replace: true }); }}>
          <label className="label" htmlFor="nombre">Nombre y apellido</label>
          <input id="nombre" value={nombre} onChange={(e) => setNombre(e.target.value)} placeholder="Abg. Nombre Apellido" />
          <label className="label" htmlFor="email" style={{ display: 'block', marginTop: '0.7rem' }}>Correo electrónico</label>
          <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="usted@estudio.com.py" />
          <label className="label" htmlFor="pass" style={{ display: 'block', marginTop: '0.7rem' }}>Contraseña</label>
          <input id="pass" type="password" placeholder="••••••••" />
          <button className="btn btn-primary btn-lg" type="submit" style={{ width: '100%', marginTop: '1rem' }}>Crear cuenta</button>
          <p className="small muted" style={{ textAlign: 'center', margin: '1rem 0 0' }}>¿Ya tienes cuenta? <Link to="/login" className="link">Ingresar</Link></p>
        </form>
        <p className="small muted" style={{ textAlign: 'center', marginTop: '1rem' }}>Acceso restringido a operadores del derecho matriculados.</p>
      </div>
    </div>
  );
}
