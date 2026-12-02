import { createContext, useContext, useState } from 'react';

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
  const [user, setUser] = useState(leerSesion);

  const login = (email, nombre) => {
    const sesion = {
      email,
      nombre: nombre || email.split('@')[0],
      role: 'admin',
      desde: new Date().toISOString(),
    };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(sesion));
    setUser(sesion);
    return sesion;
  };

  const logout = () => {
    localStorage.removeItem(STORAGE_KEY);
    setUser(null);
  };

  return <AuthContext.Provider value={{ user, login, logout }}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
