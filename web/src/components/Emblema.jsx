import { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { LogOut, Menu, Moon, Sun, X } from 'lucide-react';
import { useAuth } from '@/lib/auth.jsx';

export const NAV = [
  { to: '/', label: 'Principal' },
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/ChatLeyPy', label: 'Chat Ley Py' },
  { to: '/visor-expedientes', label: 'Visor de Expedientes' },
  { to: '/redactor', label: 'Redactor Judicial' },
  { to: '/biblioteca', label: 'Biblioteca' },
  { to: '/diccionario', label: 'Diccionario' },
  { to: '/liquidaciones', label: 'Liquidación Laboral' },
  { to: '/calculadora', label: 'Calculadora de Plazos' },
  { to: '/enlaces-interes', label: 'Enlaces de Interés' },
  { to: '/ciudadano', label: 'Espacio Ciudadano' },
];

export function Emblema({ size = 26 }) {
  return (
    <svg viewBox="0 0 48 48" width={size} height={size} aria-hidden="true">
      <circle cx="24" cy="24" r="23" fill="#0b1a29" />
      <path d="M24 10v24" stroke="#e0b25f" strokeWidth="2.2" strokeLinecap="round" />
      <path d="M14 16h20" stroke="#e0b25f" strokeWidth="2" strokeLinecap="round" />
      <path d="M14 16l-4 8h8z" stroke="#e0b25f" strokeWidth="1.6" fill="none" />
      <path d="M34 16l-4 8h8z" fill="none" stroke="#e0b25f" strokeWidth="1.6" />
      <path d="M18 34h12" stroke="#e0b25f" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}
