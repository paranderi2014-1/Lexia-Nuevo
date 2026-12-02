import { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { LogOut, Menu, Moon, Sun, X } from 'lucide-react';
import { useAuth } from '@/lib/auth.jsx';
import { NAV } from '@/components/navItems.js';

export default function Header() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [dark, setDark] = useState(() => localStorage.getItem('lexia_tema') !== 'claro');
  const [menu, setMenu] = useState(false);

  const cambiarTema = () => {
    const siguiente = !dark;
    setDark(siguiente);
    document.documentElement.classList.toggle('dark', siguiente);
    localStorage.setItem('lexia_tema', siguiente ? 'oscuro' : 'claro');
  };

  return (
    <header className="site-header">
      <div className="container header-row">
        <Link to="/" className="brand">
          <span className="brand-logo">⚖️</span>
          <span>
            <strong style={{ display: 'block', fontSize: 15, fontWeight: 800, letterSpacing: '-0.02em' }}>LexIAParaguay</strong>
            <span className="brand-sub">Asistente Jurídico Paraguayo</span>
          </span>
        </Link>

        <nav className="nav-desktop">
          {NAV.slice(0, 4).map((item) => (
            <NavLink key={item.to} to={item.to} end={item.to === '/'} className="nav-link">
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="header-actions">
          <button type="button" className="icon-btn" onClick={cambiarTema} aria-label="Cambiar tema">
            {dark ? <Sun size={16} /> : <Moon size={16} />}
          </button>
          {user ? (
            <>
              <span className="small muted user-chip">{user.nombre}</span>
              <button
                type="button"
                className="icon-btn"
                aria-label="Cerrar sesión"
                onClick={() => {
                  logout();
                  navigate('/login');
                }}
              >
                <LogOut size={16} />
              </button>
            </>
          ) : (
            <Link to="/login" className="btn btn-sm btn-outline">
              Ingresar
            </Link>
          )}
          <button type="button" className="icon-btn nav-mobile-toggle" onClick={() => setMenu((v) => !v)} aria-label="Menú">
            {menu ? <X size={16} /> : <Menu size={16} />}
          </button>
        </div>
      </div>

      <div className="nav-sub">
        <div className="container nav-scroll">
          {NAV.map((item) => (
            <NavLink key={item.to} to={item.to} className="nav-link" end={item.to === '/'}>
              {item.label}
            </NavLink>
          ))}
        </div>
      </div>

      {menu && (
        <div className="container nav-drawer">
          {NAV.map((item) => (
            <NavLink key={item.to} to={item.to} className="nav-link" end={item.to === '/'} onClick={() => setMenu(false)}>
              {item.label}
            </NavLink>
          ))}
        </div>
      )}
    </header>
  );
}
