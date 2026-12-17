import { createContext, useContext, useEffect, useState } from 'react';
import { api, setToken } from '@/lib/api.js';

const AuthContext = createContext(null);
const STORAGE_KEY = 'lexia_sesion';

function leerSesion() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null');
  } catch {
    return null;
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    const guardada = leerSesion();
    if (!guardada?.token) {
      setCargando(false);
      return;
    }
    setToken(guardada.token);
    api('/api/auth/me')
      .then((perfil) => setUser(perfil))
      .catch(() => {
        setToken(null);
        localStorage.removeItem(STORAGE_KEY);
      })
      .finally(() => setCargando(false));
  }, []);

  const guardar = (data) => {
    setToken(data.token);
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ token: data.token, user: data.user }));
    setUser(data.user);
    return data.user;
  };

  const login = async (email, password) => {
    const data = await api('/api/auth/login', { method: 'POST', body: { email, password } });
    return guardar(data);
  };

  const registro = async (email, password, nombre) => {
    const data = await api('/api/auth/registro', { method: 'POST', body: { email, password, nombre } });
    return guardar(data);
  };

  const logout = () => {
    setToken(null);
    localStorage.removeItem(STORAGE_KEY);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, cargando, login, registro, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
